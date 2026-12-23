from rodney.tools.basic_tools import DuckDuckGoSearch, URLReader


TOOL_MAP = {
    "duckduckgo_search": DuckDuckGoSearch,
    "url_reader": URLReader
}

def build_tools(names: list[str]) -> list:
    unknown = set(names) - set(TOOL_MAP)
    if unknown:
        raise ValueError(
            f"Unknown tools requested: {unknown}.\n"
            f"Tools available: {list(TOOL_MAP)}"
        )

    tools = [TOOL_MAP[name]() for name in names]
    return tools
