from typing import Type
import json

from ddgs import DDGS
from pydantic import BaseModel, Field

from rodney.tools.base import BaseTool


class DDGArgSchema(BaseModel):
    input: str = Field(
        description="Text to search the internet for"
    )
    max_results: int = Field(
        default=3,
        description="Maximum number of results to return"
    )


class DuckDuckGoSearch(BaseTool):

    name: str = "duckduckgo_search"
    description: str = (
        "Web search using DuckDuckGo. "
        "Provides up-to-date information from the internet."
    )
    arg_schema: Type[BaseModel] = DDGArgSchema

    def _run(self, input, max_results) -> str:
        results = DDGS().text(
            input,
            max_results=max_results
        )
        return json.dumps(results, indent=4)