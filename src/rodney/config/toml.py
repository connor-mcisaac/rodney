import os
import tomllib

from rodney.config.config import LLMConfig, AgentConfig


def load_config(config_path):
    with open(config_path, "rb") as f:
        data = tomllib.load(f)

    llm = LLMConfig(
        api_url=os.getenv("OPENAI_API_URL"),
        api_key=os.getenv("OPENAI_API_KEY")
    )
    config = AgentConfig(llm=llm, **data)
    return config

