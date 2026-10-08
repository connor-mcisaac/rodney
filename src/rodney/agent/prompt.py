from pydantic import BaseModel, Field, model_validator


class ReasonMessage(BaseModel):
    message_type: str = "reasoning"
    ready_to_answer: bool
    reasoning: str


class ActionMessage(BaseModel):
    message_type: str = "action"
    action: str
    tool_call: dict


class ObserveMessage(BaseModel):
    message_type: str = "observation"
    error: bool = False
    result: str


class AnswerMessage(BaseModel):
    message_type: str = "final_answer"
    final_answer: str


class ReactStep(BaseModel):
    reason: ReasonMessage
    action: ActionMessage | None = None
    observe: ObserveMessage | None = None
    answer: AnswerMessage | None = None

    @model_validator(mode="after")
    def action_and_answer_given(self):
        if self.action and self.answer:
            error = (
                "Either action or answer must be provided. "
                "Both were given."
            )
            raise ValueError(error) 
        return self

    @model_validator(mode="after")
    def action_and_answer_not_given(self):
        if not (self.action or self.answer):
            error = (
                "Either action or answer must be provided. "
                "Neither was given."
            )
            raise ValueError(error)
        return self

    @classmethod
    def from_message_dicts(cls, messages: list[dict]):
        message_dict = {
            m.get("message_type"): m
            for m in messages
        }
        if len(messages) != len(message_dict):
            raise ValueError("No duplicate message_type allowed.")

        reason = None
        action = None
        observe = None
        answer = None
        if "reasoning" in message_dict:
            reason = ReasonMessage(**message_dict["reasoning"])
        if "action" in message_dict:
            action = ActionMessage(**message_dict["action"])
        if "observation" in message_dict:
            observe = ObserveMessage(**message_dict["observation"])
        if "final_answer" in message_dict:
            answer = AnswerMessage(**message_dict["final_answer"])

        step = cls(
            reason=reason,
            action=action,
            observe=observe,
            answer=answer
        )
        return step


_REACT_PROMPT = """
Answer the following question the best you can.
You have acces to the following set of tools to help answer:

{tool_descriptions}

Use the most specifc tool available to retrieve required information.

Use the following format when answering:

{{
    "message_type": "question",
    "question": "The question you must answer."
}}
{{
    "message_type": "reasoning",
    "ready_to_answer": False,
    "reasoning": "Thought about what step to take next."
}}
{{
    "message_type": "action",
    "action": "The tool to be used. Should be one of [{tool_names}]",
    "tool_call": "Tool input, given as valid JSON"
}}
{{
    "message_type": "observation",
    "error": False,
    "result": "The output of the previous action"
}}
... The reasoning -> action -> observation loop can repeat {max_iterations} times
{{
    "message_type": "reasoning",
    "ready_to_answer": True,
    "reasoning": "Thought about final answer based on previous steps."
}}
{{
    "message_type": "final_answer",
    "final_answer": "Answer to the original question."
}}

Begin answering below:
{{
    "message_type": "question",
    "question": "{prompt}"
}}
{scratchpad}
"""
