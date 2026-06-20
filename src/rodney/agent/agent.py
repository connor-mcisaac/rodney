import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain.messages import AIMessage, HumanMessage

from tools.utils import search


load_dotenv()

model = ChatOllama(
    base_url=os.getenv("OLLAMA_URL"),
    model=os.getenv("OLLAMA_MODEL"),
    enable_reasoning=False,
    temperature=0.,
    verbose=False
)

prompt = \
"""
You are an assistant called Rodney who helps with organistion and information.

/no_think
"""

agent = create_agent(
    model=model,
    tools=[search],
    system_prompt=prompt
)
