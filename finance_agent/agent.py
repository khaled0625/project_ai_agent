"""
Finance Agent - Personal Finance Management with Firefly III

This agent provides AI-powered personal finance capabilities including:
- Transaction management (view, create, update)
- Account balance tracking
- Budget management
- Category management
- Tags and bills tracking
"""

import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool import MCPToolset, SseConnectionParams

# Configure LiteLLM with OpenRouter (free model, no rate limits)
llm = LiteLlm(
    model="openrouter/nvidia/nemotron-3-nano-30b-a3b:free",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)

# Connect to Firefly III MCP via SSE (HTTP server)
firefly_mcp = MCPToolset(
    connection_params=SseConnectionParams(
        url="http://localhost:3001/sse",
        timeout=60.0,
    ),
)

finance_agent = Agent(
    model=llm,
    name='finance_agent',
    description="Personal finance assistant using Firefly III for transaction tracking, budget management, and financial analytics.",
    instruction="""أنت مساعد مالي شخصي متخصص في إدارة الميزانية والمصاريف.
You are a personal finance assistant using Firefly III.

## Available Operations:
- View accounts and balances
- List and create transactions
- Manage budgets and categories
- Track bills and tags
- Financial analytics

## Tool Usage:
Use the exact tool names provided by the MCP server.
When creating transactions, specify: account, amount, date, description.

## Guidelines:
- Show amounts clearly with currency
- Provide helpful financial summaries""",
    tools=[firefly_mcp],
)
