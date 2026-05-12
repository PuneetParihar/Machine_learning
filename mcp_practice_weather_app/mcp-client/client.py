import os
import sys
import asyncio
from typing import Optional
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()


# ---------------- Schema Cleaning ---------------- #

UNSUPPORTED_KEYS = {"title", "default", "additionalProperties", "examples"}


def clean_schema(obj):
    if isinstance(obj, dict):
        return {
            k: clean_schema(v)
            for k, v in obj.items()
            if k not in UNSUPPORTED_KEYS
        }
    elif isinstance(obj, list):
        return [clean_schema(item) for item in obj]
    return obj


def mcp_tools_to_gemini(tools):
    gemini_tools = []

    for tool in tools:
        # print("Original tool parameters:", tool["parameters"])
        schema = clean_schema(tool["parameters"])

        gemini_tools.append({
            "name": tool["name"],
            "description": tool["description"] or "",
            "parameters": schema
        })

    return [
    {
        "function_declarations": [
            {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"]
            }
        ]
    }
    for tool in gemini_tools
]


# ---------------- MCP Client ---------------- #

class MCPClient():
    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

    async def connect_to_server(self, server_script_path: str):
        is_python = server_script_path.endswith(".py")
        is_js = server_script_path.endswith(".js")

        if not (is_python or is_js):
            raise ValueError("Server script must be a .py or .js file")

        command = "python" if is_python else "node"

        server_params = StdioServerParameters(
            command=command,
            args=[server_script_path],
            env=None
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )

        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        init = await self.session.initialize()
        print("Server initialization response:", init)

        response = await self.session.list_tools()
        print("Connected to server with tools:",
              [tool.name for tool in response.tools])

    # ---------------- Query Processing ---------------- #

    async def process_query(self, query: str) -> str:
        print("Processing query...")

        messages = [
            {
                "role": "user",
                "parts": query
            }
        ]

        # Get tools
        response = await self.session.list_tools()
        # print("response", response)
        available_tools = [{
        "name": tool.name,
        "description": tool.description,
        "parameters": tool.inputSchema
    } for tool in response.tools]
        # print("1.Available tools for this query:", available_tools)
        available_tools = mcp_tools_to_gemini(available_tools)
        # print("Available tools for this query:", available_tools)
        # Init Gemini
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=available_tools
        )

        # First response
        response = model.generate_content(messages)
        print("First response from Gemini:", messages)
        final_text = []
        assistant_message_content = []
        for part in response.candidates[0].content.parts:

            text = getattr(part, "text", None)
            function_call = getattr(part, "function_call", None)

            if text:
                final_text.append(text)
                assistant_message_content.append(part)
                print("############# text #################")
            elif function_call:
                tool_name = function_call.name
                tool_args = dict(function_call.args)
                print("############# func_call #################")

                final_text.append(f"[Calling {tool_name} with {tool_args}]")
                assistant_message_content.append(part)
                
                # Call MCP tool
                result = await self.session.call_tool(tool_name, tool_args)
                tool_result = result.content
                if isinstance(tool_result, list):
                    tool_result = "\n".join(
                    item.text for item in tool_result if hasattr(item, "text")
                )
                # print("Tool result:", result.content)
                
                messages.append({   "role": "assistant", "parts": assistant_message_content})   
                messages.append({
                        "role": "user",
                        "parts": [
                            {
                                "function_response": {
                                    "name": tool_name,
                                    "response":   {
                        "content": tool_result
                    }
                                }
                            }
                        ]
                    })
                # print("Updated messages for Gemini:", messages)

                # Send tool result back to Gemini
                tool_response = model.generate_content(messages, tools=available_tools)

                # print("#####################################################")
                # print("\n\n\nTool response from Gemini:", tool_response)
                tool_text = getattr(tool_response, "text", None)
                if tool_text:
                    final_text.append(tool_text)

        return "\n".join(final_text)

    # ---------------- Chat Loop ---------------- #

    async def chat_loop(self):
        print("\nMCP Client Started!")
        print("Type your queries or 'quit' to exit.")

        while True:
            try:
                query = input("\nQuery: ").strip()

                if query.lower() == 'quit':
                    break

                response = await self.process_query(query)
                print("\n" + response)

            except Exception as e:
                print(f"\nError: {str(e)}")

    async def cleanup(self):
        await self.exit_stack.aclose()


# ---------------- Main ---------------- #

async def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py <path_to_server_script>")
        sys.exit(1)

    client = MCPClient()

    try:
        await client.connect_to_server(sys.argv[1])
        await client.chat_loop()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())