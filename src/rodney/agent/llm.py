import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from rodney.tools.utils import search


load_dotenv()
model = ChatOpenAI(
    temperature=0,
    openai_api_base=os.environ['OPENAI_API_URL'],
    openai_api_key=os.environ['OPENAI_API_KEY'],
    max_retries=2
)

prompt = \
"""
You are an assistant called Rodney who helps with organistion and information.
"""

agent = create_agent(
    model=model,
    tools=[search],
    system_prompt=prompt
)
