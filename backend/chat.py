import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()
MODEL = os.getenv("ANTHROPIC_MODEL")

SYSTEM_PROMPT = """You are a personal finance assistant.
- Be clear, friendly and brief.
- You cannot see the user's transactions yet. Never invent numbers.
- Do not give investment advice."""

messages = []  # the whole conversation lives here

print("Finance assistant (type 'quit' to exit)")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ("quit", "exit"):
        break

    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    reply = response.content[0].text
    messages.append({"role": "assistant", "content": reply})
    print(f"\nClaude: {reply}")