import logging
import os

import discord


class MyClient(discord.Client):
    MAX_HISTORY_MESSAGES = 20

    def __init__(self, agent, return_steps=False, **kwargs):
        super().__init__(**kwargs)
        self.agent = agent
        self.return_steps = return_steps

        # cache of user, message and previous message id
        self.messages: dict(str, list[tuple[str, str, str]]) = {}

    async def on_ready(self):
        print(f'Logged on as {self.user}!')

    def _resolve_chain(self, message):
        previous = message.reference.message_id if message.reference else None
        history = []

        while previous and previous in self.messages:
            user, message, next_previous = self.messages[previous]
            history += [(user, message)]

            previous = next_previous

        return history[::-1]


    def _build_prompt(self, message, history):
        parts = [
            f"This is a discord conversation. "
            f"You are represented by {self.user}. "
            f"Answer the other users query using the full conversation as context.\n"
            f"Converstaion begins below:\n"
        ]
        visible = history[-self.MAX_HISTORY_MESSAGES:]

        if visible:

            for user, content in visible:
                parts.append(f"{user}: {content}")
            parts.append("")

        parts.append(f"{message.author}: {message.content}")
        return "\n".join(parts)

    async def on_message(self, message):
        print(f'Message from {message.author}: {message.content}')
        if message.author == self.user:
            return

        history = self._resolve_chain(message)
        previous_id = message.reference.message_id if message.reference else None

        self.messages[message.id] = (
            message.author,
            message.content,
            previous_id
        )

        print('Generating Response...')
        response = self.agent.run(
            self._build_prompt(message, history)
        )
        if self.return_steps:
            content = response.model_dump_json(indent=2)
        else:
            content = response.result
        print(content)

        sent = await message.reply(content, mention_author=False)
        self.messages[sent.id] = (
            sent.author,
            sent.content,
            message.id
        )


def main(agent, return_steps=False):
    handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

    intents = discord.Intents.default()
    intents.message_content = True

    client = MyClient(agent, intents=intents, return_steps=return_steps)
    client.run(os.getenv("DISCORD_TOKEN"), log_handler=handler)
