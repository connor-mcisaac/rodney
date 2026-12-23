def _build_prompt(name, conversation):
    prompt = [
        f"Below is a conversation. "
        f"You are represented by {name}. "
        f"Answer the other users query using the full conversation as context.\n"
        f"Converstaion begins below:\n"
    ]
    parts = prompt + conversation
    return "\n".join(parts)


def main(agent, return_steps=False):
    conversation = []
    print("This is a chat with your Local LLM agent.")
    print("Type a message to begin.")
    print("To clear conversation history enter: clear")
    print("To end the session enter: exit")
    print("")

    while True:
        print("Type query to begin:")
        query = input()

        stripped = query.strip()
        if stripped == "exit":
            break
        elif stripped == "clear":
            conversation = []
            continue

        conversation += [f"User: {query}"]

        response = agent.run(_build_prompt(agent.name, conversation))
        conversation += [f"{agent.name}: {response.result}"]

        print("Response:")
        if return_steps:
            print(response.model_dump_json(indent=2))
        else:
            print(response.result)
        print("")
