import logging
import os

from dotenv import load_dotenv
import discord
from langchain_openai import ChatOpenAI

from rodney.agent.react import ReactAgent
from rodney.tools.basic_tools import DuckDuckGoSearch


class MyClient(discord.Client):

    def __init__(self, agent, **kwargs):
        super().__init__(**kwargs)
        self.agent = agent

    async def on_ready(self):
        print(f'Logged on as {self.user}!')

    async def on_message(self, message):
        print(f'Message from {message.author}: {message.content}')
        if message.author == self.user:
            return

        print('Generating Response...')
        response = self.agent.run(message.content)
        content = response.result
        print(response)
        await message.channel.send(content)


def main():
    handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

    intents = discord.Intents.default()
    intents.message_content = True

    load_dotenv()
    llm = ChatOpenAI(
        base_url=os.getenv("OPENAI_API_URL"),
        api_key=os.getenv("OPENAI_API_KEY")
    )
    ddgs = DuckDuckGoSearch()
    agent = ReactAgent(llm, tools=[ddgs])
    client = MyClient(agent, intents=intents)
    client.run(os.getenv("DISCORD_TOKEN"), log_handler=handler)
