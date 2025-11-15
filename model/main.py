import os
import json
import httpx
# from dotenv import load_dotenv
from openai import OpenAI

# load_dotenv()
client = OpenAI()  # api_key=os.getenv("API_KEY")

# 1. Define a list of callable tools for the model
tools = [
    {
        "type": "function",
        "name": "get_stock_price",
        "description": "Fetch the latest stock price for a given symbol.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "A stock symbol like AAPL or TSLA",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "type": "function",
        "name": "get_market_cap",
        "description": "Fetch the latest market cap for a given symbol.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "A stock symbol like AAPL or TSLA",
                },
            },
            "required": ["symbol"],
        },
    },
]

# Tool endpoints
TOOL_ENDPOINTS = {
    "get_stock_price": "http://tool:8000/price",
    "get_market_cap": "http://tool:8000/market_cap"
}


def call_tool(tool_name, args):
    """Call external tool via HTTP and return result."""
    with httpx.Client() as http_client:
        res = http_client.post(TOOL_ENDPOINTS[tool_name], json=args)
        res.raise_for_status()
        return res.json()


def get_stock_info(symbol: str) -> str:
    """Get stock price and market cap for a given symbol using model and tools."""
    # Create a running input list we will add to over time
    input_list = [
        {"role": "user", "content": f"What is the stock price and market cap for {symbol}?"}
    ]

    # 2. Prompt the model with tools defined
    response = client.responses.create(
        model="gpt-5-nano",
        tools=tools,  # type: ignore
        input=input_list,  # type: ignore
    )

    # Save function call outputs for subsequent requests
    input_list += response.output

    for item in response.output:
        # print("--- item in input list:", item)
        if item.type == "function_call":
            if item.name in ["get_stock_price", "get_market_cap"]:
                # 3. Execute the function logic
                result = call_tool(item.name, json.loads(item.arguments))
                
                # 4. Provide function call results to the model
                input_list.append({
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": json.dumps(result)
                })

    res = client.responses.create(
        model="gpt-5-nano",
        instructions="Respond with the stock information from the tools.",
        tools=tools,  # type: ignore
        input=input_list,  # type: ignore
    )
    # print("--- Instructions:", res.instructions, '\n--- Model:', res.model)
    return res.output_text

if __name__ == "__main__":
    symbol = os.getenv("TICKER", "AAPL").strip().upper()
    print(f"Fetching stock info for: {symbol}")
    output = get_stock_info(symbol)
    print("Output:\n" + output)