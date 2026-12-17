import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[
        {"role": "user", "content": "Reply with exactly: OnboardFlow is connected."}
    ],
)

text = "".join(block.text for block in response.content if block.type == "text")
print(text)
print(response.usage)