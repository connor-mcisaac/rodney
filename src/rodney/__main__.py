from langchain_openai import ChatOpenAI

from rodney.config.cli import parse_args
from rodney.config.toml import load_config
from rodney.tools import build_tools
from rodney.agent.react import ReactAgent
from rodney.interface import INTERFACE_MAP


def main():
    args = parse_args()
    config = load_config(args.config)

    tools = build_tools(config.tools)
    llm = ChatOpenAI(
        base_url=config.llm.api_url,
        api_key=config.llm.api_key
    )
    agent = ReactAgent(
        llm=llm,
        tools=tools,
        name=config.name,
        max_iterations=config.max_iterations
    )

    interface = INTERFACE_MAP[config.interface](agent)
