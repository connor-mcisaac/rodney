import json
import logging

from pydantic import BaseModel, model_validator, ValidationError


logger = logging.getLogger(__name__)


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


class StepParseError(Exception):
    pass


class StepParseErrorMessage(BaseModel):
    message_type: str = "step_parse_error"
    messages: list[dict]
    error_message: str


class ReactStep(BaseModel):
    reason: ReasonMessage | None = None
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
            for m in messages[::-1]
            if isinstance(m, dict)
        }

        reason = None
        action = None
        answer = None

        if "reasoning" in message_dict:
            try:
                reason = ReasonMessage(**message_dict["reasoning"])
            except ValidationError as e:
                raise StepParseError(
                    f"Failed to parse reason message:\n"
                    f"{message_dict["reasoning"]}\n\n"
                    f"Error message:\n{e}"
                )
        else:
            logger.warning(
                "'reasoning' message missing from step, "
                "Attempting to continue."
            )

        if "action" in message_dict:
            action_message = message_dict["action"]
            tool_call = action_message.get("tool_call")
            if isinstance(tool_call, str):
                logger.warning(
                    "Model provided an 'action' message with a "
                    "str tool_call, expected a json dict. "
                    "Attempting to parse string."
                )
                try:
                    tool_call = json.loads(tool_call)
                except json.JSONDecodeError:
                    logger.warning("Couldn't parse tool_call")
                    tool_call = dict()
                action_message["tool_call"] = tool_call

            try:
                action = ActionMessage(**action_message)
            except ValidationError as e:
                raise StepParseError(
                    f"Failed to parse action message:\n"
                    f"{action_message}\n\n"
                    f"Error message:\n{e}"
                )
            if "observation" in message_dict:
                logger.warning(
                    "Model generated an 'observation' message along with "
                    "an 'action' message. This is fabricated and will be dropped."
                )
            if "final_answer" in message_dict:
                _ = message_dict.pop("final_answer", None)
                logger.warning(
                    "Model generated a 'final_answer' message along with "
                    "an 'action' message. "
                    "An observation must be recieved before answering. "
                    "Drop the answer and continue."
                )

        if "observation" in message_dict:
            logger.warning(
                "'observation' messages should be supplied after the model "
                "not with it. Dropping 'observation'"
            )
        if "final_answer" in message_dict:
            try:
                answer = AnswerMessage(**message_dict["final_answer"])
            except ValidationError as e:
                raise StepParseError(
                    f"Failed to parse final answer message:\n"
                    f"{message_dict["final_answer"]}\n\n"
                    f"Error message:\n{e}"
                )

        try:
            step = cls(
                reason=reason,
                action=action,
                observe=None,
                answer=answer
            )
        except ValidationError as e:
            raise StepParseError(
                f"Failed to construct react step from :\n"
                f"{message_dict}\n\n"
                f"Error message:\n{e}"
            )

        return step


_REACT_PROMPT = """
Answer the following question the best you can.
You have access to the following set of tools to help answer:

{tool_descriptions}

Use the most specifc tool available to retrieve required information.

Use the following format when answering:

{{
    "message_type": "question",
    "question": "The question you must answer."
}}
{{
    "message_type": "reasoning",
    "ready_to_answer": false,
    "reasoning": "Thought about what step to take next."
}}
{{
    "message_type": "action",
    "action": "The tool to be used. Should be one of [{tool_names}]",
    "tool_call": "Tool input, given as valid JSON"
}}
{{
    "message_type": "observation",
    "error": false,
    "result": "The output of the previous action"
}}
... The reasoning -> action -> observation loop can repeat {max_iterations} times
{{
    "message_type": "reasoning",
    "ready_to_answer": true,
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
