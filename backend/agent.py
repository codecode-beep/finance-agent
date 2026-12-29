import json
import os
from datetime import date

from anthropic import Anthropic
from dotenv import load_dotenv

from tools import TOOLS, run_tool

load_dotenv()

client = Anthropic()
MODEL = os.getenv("ANTHROPIC_MODEL")

SYSTEM_PROMPT = f"""You are a personal finance assistant.
Today's date is {date.today().isoformat()}.

Rules:
- For any question about the user's spending, use the tools.
- Never calculate, estimate or guess numbers yourself. Only state numbers that come from a tool result.
- If no tool can answer the question, say so honestly.
- Be clear, friendly and brief. Do not give investment advice."""

messages = []

print("Finance agent (type 'quit' to exit)")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ("quit", "exit"):
        break

    messages.append({"role": "user", "content": user_input})

    # The tool loop: keep going until Claude gives a final answer.
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Save Claude's turn (it may contain text AND tool requests).
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break  # Claude is done: no more tools needed.

        # Claude asked for one or more tools: run each one.
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  🔧 Claude calls: {block.name}({block.input})")
                result = run_tool(block.name, block.input)
                print(f"  📊 Your code returns: {result}")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })

        # Send the results back as a "user" message.
        messages.append({"role": "user", "content": tool_results})

    # Print only the text parts of Claude's final answer.
    reply = "".join(block.text for block in response.content if block.type == "text")
    print(f"\nClaude: {reply}")