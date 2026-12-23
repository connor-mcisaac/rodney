from rodney.agent.base import BaseAgent, AgentResult
from rodney.agent.prompt import ObserveMessage, ReactStep, StepParseError, StepParseErrorMessage, _REACT_PROMPT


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

            try:
                step = ReactStep.from_message_dicts(response.messages)
            except StepParseError as e:
                step = StepParseErrorMessage(
                    messages=response.messages,
                    error_message=str(e)
                )
                scratchpad += "\n" + step.model_dump_json(indent=4)
                steps += [step]
                continue

            if step.answer:
                result = AgentResult(
                    result=step.answer.final_answer,
                    steps=steps + [step]
                )
                return result

            if step.reason:
                scratchpad += "\n" + step.reason.model_dump_json(indent=4)
            if step.action:
                scratchpad += "\n" + step.action.model_dump_json(indent=4)
                try:
                    result = self._call_tool(
                        step.action.action,
                        step.action.tool_call
                    )
                    error = False
                except KeyError:
                    result = (
                        f"No tool available called: {step.action.action}\n"
                        f"Available tools are: [{self._tool_names}]"
                    )
                    error = True
                except Exception as e:
                    result = (
                        f"Tool {step.action.action} raised an exception: {e}"
                    )
                    error = True
                step.observe = ObserveMessage(
                    error=error,
                    result=result
                )
                scratchpad += "\n" + step.observe.model_dump_json(indent=4)
            
            steps += [step]
            
        return AgentResult(steps=steps)