from claude_agent_sdk import tool, create_sdk_mcp_server


@tool("calculator","A simple calculator tool that can perform basic arithmetic operations.",{"a": float, "b": float, "operation": str})
def calculator(a,b,operation):
    result = None
    if operation=="add":
        result = a + b
    elif operation=="subtract":
        result = a - b
    elif operation=="multiply":
        result = a * b
    elif operation=="divide":
        if b == 0:
            return "Error: Division by zero"
        result = a / b
    return {"content":[{
        "type": "text",
        "text": str(result)
    }]}

@tool("web_search","A tool to perform web   .",{"query": str})
def web_search(query):
    # This is a stub function for web search. In a real implementation, you would call an actual web search API.
    return {"content":[{
        "type": "text",
        "text": f"Search results for query: {query}"
    }]
    }

sample_server = create_sdk_mcp_server(
    name = "sample_server",
    version = "1.0.0",
    tools = [calculator, web_search]
)

