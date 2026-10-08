from rodney.agent.base import BaseAgent, AgentResult
from rodney.agent.prompt import ObserveMessage, ReactStep, _REACT_PROMPT


class ReactAgent(BaseAgent):
    _PROMPT = _REACT_PROMPT

    def _construct_prompt(self, prompt: str, scratchpad: str) -> str:
        prompt = self._PROMPT.format(
            tool_descriptions=self._tool_descriptions,
            tool_names=self._tool_names,
            max_iterations=self.max_iterations,
            prompt=prompt,
            scratchpad=scratchpad
        )
        return prompt

    def run(self, prompt: str) -> AgentResult:
        scratchpad = ""
        steps = []
        iterations = 0

        while iterations < self.max_iterations:
            iterations += 1
            full_prompt = self._construct_prompt(prompt, scratchpad)
            response = self.call_llm(full_prompt)
            scratchpad += response.raw

            step = ReactStep.from_message_dicts(response.messages)

            if step.answer:
                result = AgentResult(
                    result=step.answer.final_answer,
                    steps=steps + [step]
                )
                return result

            if step.action:
                result = self._call_tool(
                    step.action.action,
                    step.action.tool_call
                )
                step.observe = ObserveMessage(
                    error=False,
                    result=result
                )
                scratchpad += "\n" + step.observe.model_dump_json(indent=4)
            
            steps += [step]
            
        return AgentResult(steps=steps)