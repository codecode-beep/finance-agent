import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()  # uses your ant login automatically
MODEL = os.getenv("ANTHROPIC_MODEL")

response = client.messages.create(
    model=MODEL,
    max_tokens=200,
    messages=[
        {"role": "user", "content": "Say hello in one short sentence."}
    ],
)

print(response.content[0].text)
print(response.usage)