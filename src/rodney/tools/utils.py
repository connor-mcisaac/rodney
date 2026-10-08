from rodney.tools.base import BaseTool, func_tool


def _check_tool(tool):
    if isinstance(tool, BaseTool):
        return tool
    elif callable(tool):
        return func_tool(tool)
    raise TypeError(f"{tool} is not a Tool or Callable.")