from abc import ABC, abstractmethod
from typing import Any, Sequence, Callable
import json
import logging

from pydantic import BaseModel, Field

from rodney.tools.base import BaseTool
from rodney.tools.utils import _check_tool


logger = logging.getLogger(__name__)


class AgentResult(BaseModel):
    result: str = ""
    steps: list[Any] = Field(default_factory=list)


class LLMResponse(BaseModel):
    raw: str = ""
    messages: list[dict] = Field(default_factory=list)


class BaseAgent(ABC):
    _PROMPT = ""

    def __init__(
        self,
        llm: Any,
        tools: Sequence[BaseTool | Callable[..., str]] | None = None,
        name: str = "base_agent",
        max_iterations: int = 10
    ):
        self.name = name
        self.llm = llm
        self.max_iterations = max_iterations

        tools = tools or []
        self.tools = [_check_tool(t) for t in tools]
        self.tool_dict = {t.name: t for t in self.tools}

    @property
    def _tool_names(self) -> str:
        return ", ".join([t.name for t in self.tools])

    @property
    def _tool_descriptions(self) -> str:
        tool_descriptions = [
            f"name: {t.name}\n"
            f"description: {t.description}\n"
            f"input schema: {t.arg_schema_str}"
            for t in self.tools
        ]
        return "\n\n".join(tool_descriptions)

    def _call_llm(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.content

    def _parse_call_llm(self, raw: str) -> LLMResponse:
        decoder = json.JSONDecoder()
        response = raw
        messages = []
        while "{" in response:
            idx = response.index("{")
            response = response[idx:]

            try:
                message, idx = decoder.raw_decode(response)
            except json.JSONDecodeError:
                logger.warning(
                    f"Skipping invalid JSON in LLM response:\n{response}"
                )
                response = response[1:]
                continue

            messages += [message]
            response = response[idx:]
        return LLMResponse(raw=raw, messages=messages)

    def call_llm(self, prompt: str) -> LLMResponse:
        logger.info(f"Calling LLM with {len(prompt)} character prompt.")
        logger.debug(f"Calling LLM with prompt:\n{prompt}")
        raw = self._call_llm(prompt)

        logger.info(f"Response recieved with length {len(raw)}")
        logger.debug(f"Response recieved:\n{raw}")

        response = self._parse_call_llm(raw)
        logger.info(f"Response seperated into {len(response.messages)} messages.")
        logger.debug(f"Messages parsed:\n{response.model_dump_json(exclude="raw", indent=4)}")
        return response

    def _call_tool(self, tool_name: str, tool_call: str) -> str:
        tool = self.tool_dict[tool_name]
        result = tool.run(tool_call)
        return result

    @abstractmethod
    def run(self, prompt: str) -> AgentResult:
        pass

    

