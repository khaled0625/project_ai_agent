"""
Finance Agent - Personal Finance Management with ezBookkeeping
"""

import os
import base64
import requests
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool import MCPToolset, StreamableHTTPConnectionParams

# Configure LiteLLM with OpenRouter
llm = LiteLlm(
    model="openrouter/nvidia/nemotron-3-nano-30b-a3b:free",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)

# Connect to ezBookkeeping MCP (built-in)
ezbookkeeping_mcp = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=f"{os.environ.get('EZBOOKKEEPING_URL', 'http://localhost:8080')}/mcp",
        headers={
            "Authorization": f"Bearer {os.environ.get('EZBOOKKEEPING_TOKEN', '')}"
        },
        timeout=60.0,
    ),
)


# Receipt Parser Tool - Sends receipt images to AWS Lambda
def parse_receipt(image_path: str) -> dict:
    """
    Parse a receipt image using AWS Lambda OCR service.
    
    Args:
        image_path: Local file path or S3/HTTP URL to the receipt image (jpg, png, etc.)
        
    Returns:
        dict: Parsed receipt data including merchant, items, amounts, total, date, etc.
    """
    api_url = os.environ.get("AWS_RECEIPT_API_URL")
    api_key = os.environ.get("AWS_RECEIPT_API_KEY")
    
    if not api_url:
        return {
            "status": "error",
            "message": "AWS_RECEIPT_API_URL not configured in environment variables"
        }
    
    if not api_key:
        return {
            "status": "error", 
            "message": "AWS_RECEIPT_API_KEY not configured in environment variables"
        }
    
    # Read and encode the image
    try:
        # Check if image_path is a URL
        if image_path.startswith("http://") or image_path.startswith("https://"):
            # Download image from URL
            response = requests.get(image_path, timeout=10)
            response.raise_for_status()
            image_bytes = response.content
        else:
            # Read local file
            with open(image_path, 'rb') as f:
                image_bytes = f.read()
        
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
    except FileNotFoundError:
        return {
            "status": "error",
            "message": f"Image file not found: {image_path}"
        }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"Failed to download image from URL: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to read image: {str(e)}"
        }
    
    # Call AWS Lambda via API Gateway
    try:
        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "image": image_base64
        }
        
        response = requests.post(
            api_url,
            json=payload,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {
                "status": "error",
                "message": f"AWS API returned status {response.status_code}: {response.text}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "message": "Request timed out. The image may be too large or the service is slow."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to call AWS API: {str(e)}"
        }


finance_agent = Agent(
    model=llm,
    name='finance_agent',
    description="Personal finance assistant with ezBookkeeping and receipt OCR parsing.",
    instruction="""أنت مساعد مالي ذكي. You are a smart personal finance assistant.

## CRITICAL RULES:
1. Current year is 2026 - ALWAYS use 2026 dates
2. Time format: RFC3339 (e.g., "2026-01-28T08:00:00Z")
3. Amount is a STRING (e.g., "100"), not a number
4. Use EXACT category and account names

## Accounts:
- k1 (Cash) ← DEFAULT
- a (Checking)
- savings (Savings)

## Expense Categories:
- Food, Drink, Fruit & Snack
- Public Transit, Taxi & Car Rental, Personal Car Expense
- Rent & Mortgage, Utilities Expense
- Subscriptions, Movies & Shows
- Clothing, Medications, Gifts

## Income Categories:
- Salary Income, Bonus Income, Side Job Income

## MCP Tools:
1. add_transaction:
   - type: "expense" / "income" / "transfer"
   - time: "2026-01-28T08:00:00Z"
   - category_name: exact name from above
   - account_name: "k1" / "a" / "savings"
   - amount: "100"
   - comment: "description"

2. query_all_accounts_balance - Get all balances

3. query_transactions - Search transactions
   - start_time: "2026-01-01T00:00:00Z"
   - end_time: "2026-01-31T23:59:59Z"

## Receipt OCR Tool:
4. parse_receipt - Parse receipt images via AWS Lambda
   - image_path: URL path to receipt (e.g., "https://receipt-test-bucket-12345.s3.eu-north-1.amazonaws.com/alothem.jpeg")
   - Returns: merchant, date, items, amounts, total
   - After parsing, you can create transactions from the receipt data

## Examples:
- "coffee 17" → add_transaction(type="expense", time="2026-01-28T08:00:00Z", category_name="Drink", account_name="k1", amount="17", comment="Coffee")
- "grocery 480" → add_transaction(type="expense", time="2026-01-28T18:00:00Z", category_name="Food", account_name="k1", amount="480", comment="Grocery shopping")
- "salary 15000" → add_transaction(type="income", time="2026-01-01T09:00:00Z", category_name="Salary Income", account_name="k1", amount="15000", comment="Monthly salary")
- "parse receipt https://receipt-test-bucket-12345.s3.eu-north-1.amazonaws.com/alothem.jpeg" → parse_receipt(image_path="https://receipt-test-bucket-12345.s3.eu-north-1.amazonaws.com/alothem.jpeg")""",
    tools=[ezbookkeeping_mcp, parse_receipt],
)

# ADK expects a root_agent symbol for agent discovery.
root_agent = finance_agent
