from typing import Type
import json

import requests
from bs4 import BeautifulSoup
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


class URLReaderArgSchema(BaseModel):
    url: str = Field(
        description="The URL of the web page to fetch and read"
    )
    max_chars: int = Field(
        default=4000,
        description="Maximum number of characters of page text to return"
    )


class URLReader(BaseTool):

    name: str = "url_reader"
    description: str = (
        "Fetch a web page URL and extract its readable text content. "
        "Useful for reading urls identified in search results."
    )
    arg_schema: Type[BaseModel] = URLReaderArgSchema

    def _run(self, url, max_chars) -> str:
        response = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "rodney-agent/0.1)"}
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        if len(text) > max_chars:
            text = f"{text[:max_chars]}\n... [truncated]"
        return text