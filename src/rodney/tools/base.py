from abc import ABC, abstractmethod
from collections.abc import Callable, Awaitable
import inspect
import json

from pydantic import BaseModel, ConfigDict, create_model, Field


class EmptySchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _infer_arg_schema(func):
    func_name = getattr(func, "__name__")
    signature = inspect.signature(func)
    args = {}
    for name, param in signature.parameters.items():
        description = getattr(param.annotation, "__metadata__", tuple())
        description = "\n".join(description)
        if param.default is inspect.Parameter.empty:
            field = Field(description=description)
        else:
            field = Field(
                default=param.default,
                description=description
            )
        args[name] = (param.annotation, field)
    return create_model(f"{func_name}_args", **args)


class BaseTool(BaseModel, ABC):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    arg_schema: type[BaseModel] = EmptySchema

    def parse_arguments(self, tool_call):
        args = self.arg_schema.model_validate(tool_call)
        return args.model_dump()

    @abstractmethod
    def _run(self):
        pass

    def run(self, tool_call):
        args = self.parse_arguments(tool_call)
        return self._run(**args)

    @property
    def arg_schema_str(self):
        json_schema = self.arg_schema.model_json_schema()
        return json.dumps(json_schema, indent=2)


class FuncTool(BaseTool):

    func: Callable[..., str]

    def _run(self, *args, **kwargs):
        return self.func(*args, **kwargs)


def func_tool(func, name=None, description=None, arg_schema=None):
    if name is None:
        name = getattr(func, "__name__")

    if description is None:
        description = inspect.getdoc(func) or ""

    if arg_schema is None:
        arg_schema = _infer_arg_schema(func)

    tool = FuncTool(
        name=name,
        description=description,
        arg_schema=arg_schema,
        func=func
    )
    return tool
