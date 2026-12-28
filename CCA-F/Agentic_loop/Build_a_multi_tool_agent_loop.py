import asyncio
import os
from dotenv import load_dotenv
from anthropic import Anthropic
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage
from calculator_and_web_search_stub import sample_server

load_dotenv()

openrouter_key = os.getenv("OPENROUTER_API_KEY")
model = os.getenv("model")

options = ClaudeAgentOptions(
    model=model,
    env={
        "ANTHROPIC_BASE_URL": "https://openrouter.ai/api",
        "ANTHROPIC_AUTH_TOKEN": openrouter_key,
        "ANTHROPIC_API_KEY": "",  # explicitly blank to block subscription/API-key fallback
    },
    mcp_servers={"sample_server": sample_server},
    allowed_tools=["mcp__sample_server__calculator", "mcp__sample_server__web_search"],
)

async def main():
    async for message in query(
        prompt="what is 5+5?",
        options=options
    ):
        print("message:", message)
        if isinstance(message, ResultMessage) and message.subtype == "success":
            print("Tool call is working")
             print("message:", message)

asyncio.run(main())


# client = Anthropic(
#     api_key=os.getenv("OPENROUTER_API_KEY"),
#     base_url=os.getenv("ANTHROPIC_BASE_URL")
# )

# response = client.messages.create(
#     model=os.getenv("model"),
#     max_tokens=1000,
#     messages=[
#         {
#             "role": "user",
#             "content": "Explain MCP in simple terms."
#         }
#     ]
# )
# print(response)
# for i in response.content:
#     if i.type=="text":
#         print(i.text)