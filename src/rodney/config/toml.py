import os
import tomllib

from rodney.config.config import LLMConfig, AgentConfig, InterfaceConfig


def load_config(config_path):
    with open(config_path, "rb") as f:
        data = tomllib.load(f)

    llm = LLMConfig(
        api_url=os.getenv("OPENAI_API_URL"),
        api_key=os.getenv("OPENAI_API_KEY")
    )

    sections = ["agent", "interface"]
    for section in sections:
        if section not in data:
            raise ValueError(
                f"[{section}] must be included in the config file."
            )

    agent_config = AgentConfig(llm=llm, **data["agent"])
    interface_config = InterfaceConfig(**data["interface"])
    return agent_config, interface_config

