from pydantic import BaseModel, Field, SecretStr


class LLMConfig(BaseModel):
    api_url: str = "http://localhost:8080"
    api_key: SecretStr = SecretStr("")


class AgentConfig(BaseModel):
    name: str = "rodney"

    llm: LLMConfig = Field(default_factory=LLMConfig)
    tools: list[str] = Field(default_factory=list)
    max_iterations: int = 10

class InterfaceConfig(BaseModel):
    interface: str = "cli"
    return_steps: bool = False
