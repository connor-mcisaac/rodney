from langchain_openai import ChatOpenAI

from rodney.config.cli import parse_args
from rodney.config.toml import load_config
from rodney.tools import build_tools
from rodney.agent.react import ReactAgent
from rodney.interface import INTERFACE_MAP


def main():
    args = parse_args()
    agent_config, interface_config = load_config(args.config)

    tools = build_tools(agent_config.tools)
    llm = ChatOpenAI(
        base_url=agent_config.llm.api_url,
        api_key=agent_config.llm.api_key
    )
    agent = ReactAgent(
        llm=llm,
        tools=tools,
        name=agent_config.name,
        max_iterations=agent_config.max_iterations
    )

    interface = INTERFACE_MAP[interface_config.interface](
        agent, return_steps=interface_config.return_steps
    )
