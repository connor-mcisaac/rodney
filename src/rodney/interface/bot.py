import logging
import os

from dotenv import load_dotenv
import discord

from rodney.agent.llm import agent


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

        user_message = {
            "messages":
            [{"role": "user", "content": message.content}]
        }

        print('Generating Response...')
        response = self.agent.invoke(user_message)
        content = response["messages"][-1].content
        print(response)
        await message.channel.send(content)


def main():
    handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

    intents = discord.Intents.default()
    intents.message_content = True

    client = MyClient(agent, intents=intents)
    client.run(os.getenv("DISCORD_TOKEN"), log_handler=handler)
