"""
Temp Agent - AWS Connector with Google Auth

This agent provides AWS backend processing functionality with Google authentication
through Arcade AI's hosted tools.
"""

import os
import requests
from arcadepy import Arcade
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm


# Configure LiteLLM with OpenRouter
llm = LiteLlm(
    model="openrouter/nvidia/nemotron-3-nano-30b-a3b:free",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)


# Initialize Arcade client
def get_arcade_client() -> Arcade:
    """Get an initialized Arcade client."""
    api_key = os.environ.get("ARCADE_API_KEY")
    if not api_key:
        raise ValueError("ARCADE_API_KEY environment variable is not set")
    return Arcade(api_key=api_key)


def get_user_id() -> str:
    """Get the user ID for Arcade (typically the user's email)."""
    return os.environ.get("ARCADE_USER_ID", "user@example.com")


def authorize_and_run_tool(tool_name: str, input_data: dict, user_id: str) -> dict:
    """
    Helper function to authorize and run any Arcade tool.
    Handles OAuth flow if needed.
    """
    client = get_arcade_client()
    
    # Start the authorization process
    auth_response = client.tools.authorize(
        tool_name=tool_name,
        user_id=user_id,
    )
    
    # If authorization is not completed, return the auth URL
    if auth_response.status != "completed":
        return {
            "status": "authorization_required",
            "message": f"Please authorize access by visiting this URL: {auth_response.url}",
            "auth_url": auth_response.url
        }
    
    # Run the tool
    response = client.tools.execute(
        tool_name=tool_name,
        input=input_data,
        user_id=user_id
    )
    
    return {
        "status": "success",
        "data": response.output.value if response.output else None
    }

def extract_receipt_from_s3(s3_url: str) -> dict:
    """
    Takes an S3 URL of a supermarket receipt image and extracts merchant and total info via AWS Lambda.
    
    Args:
        s3_url (str): The direct URL or pre-signed S3 URL of the receipt image.
    
    Returns:
        dict: The extracted merchant name and grand total.
    """
    url = os.environ.get(
        "AWS_RECEIPT_API_URL",
        "https://7d48pldlwd.execute-api.eu-north-1.amazonaws.com/prod/parse"
    )
    
    api_key = os.environ.get(
        "AWS_RECEIPT_API_KEY",
        "rTHjnJ7scX8Kce2otiOLi9lXfsUFs8Ph1I1eYhO7" # Your verified API Key
    )
    
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    # Matching the Lambda's expected key: 'image_url'
    payload = {"image_url": s3_url}
    
    try:
        response = requests.post(
            url, 
            json=payload, 
            headers=headers, 
            timeout=45 # Increased timeout because ADE processing takes time
        )
        
        if response.status_code == 200:
            return {
                "status": "success",
                "extracted_info": response.json()
            }
        else:
            return {
                "status": "error",
                "code": response.status_code,
                "details": response.text
            }
            
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Create the agent
temp_agent = Agent(
    model=llm,
    name="temp_agent",
    description="AWS connector agent specializing in Supermarket Receipt extraction.",
    instruction="""You are a Receipt Processing Assistant. 

When a user provides a URL to an image of a receipt (from S3 or elsewhere):
1. Use the 'extract_receipt_from_s3' tool to process the image.
2. Once you get the result (e.g., Merchant: HyperPanda, Total: 87), present it clearly to the user.
3. If the result contains 'null' or an error, explain that the image might not be a clear receipt or there was a processing issue.

Always confirm the merchant name and the grand total to the user once processed.
""",
    tools=[extract_receipt_from_s3],
)

# ADK expects a root_agent symbol for agent discovery.
root_agent = temp_agent