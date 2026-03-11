"""Test DeepSeek API directly."""
import os
from openai import OpenAI

# Load environment
from dotenv import load_dotenv
from pathlib import Path
env_path = Path("/Users/mac/Desktop/health-supplement-agent/.dev.env")
load_dotenv(dotenv_path=env_path)

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

# Test simple completion
print("Testing simple completion...")
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "user", "content": "Say 'Hello World' and nothing else."}
    ]
)
print(f"Response: {response.choices[0].message.content}")

# Test with tools
print("\nTesting with tools...")
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"}
                },
                "required": ["location"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "user", "content": "What's the weather in Beijing?"}
    ],
    tools=tools
)

print(f"Response type: {type(response.choices[0].message)}")
print(f"Has tool_calls: {hasattr(response.choices[0].message, 'tool_calls')}")
if response.choices[0].message.tool_calls:
    print(f"Tool calls: {response.choices[0].message.tool_calls}")
else:
    print(f"Content: {response.choices[0].message.content}")
