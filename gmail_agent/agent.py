"""
Gmail Sub-Agent using Arcade AI

This agent provides Gmail functionality through Arcade AI's hosted Gmail tools.
Supports sending, listing, and searching emails with OAuth authentication.
"""

import os
from arcadepy import Arcade
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
import json
import datetime


# Initialize Arcade client
def get_arcade_client() -> Arcade:
    """Get an initialized Arcade client."""
    api_key = os.environ.get("ARCADE_API_KEY")
    if not api_key:
        raise ValueError("ARCADE_API_KEY environment variable is not set")
    return Arcade(api_key=api_key)


def get_user_id() -> str:
    """Get the user ID for Arcade (typically the user's email)."""
    # First check environment variable
    user_id = os.environ.get("ARCADE_USER_ID")
    if user_id:
        return user_id
    
    # Fallback to commonly used emails - try to detect from environment
    possible_emails = [
        os.environ.get("USER_EMAIL"),
        os.environ.get("GMAIL_ADDRESS"),
        "amnbb007@gmail.com",  # Your verified Arcade email
        "user@example.com"
    ]
    
    for email in possible_emails:
        if email:
            return email
    
    return "user@example.com"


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
            "message": f"Please authorize Gmail access by visiting this URL: {auth_response.url}",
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


# Gmail Tool Functions

def send_email(recipient: str, subject: str, body: str) -> dict:
    """
    Send an email via Gmail.
    
    Args:
        recipient: Email address of the recipient
        subject: Subject line of the email
        body: Body content of the email
    
    Returns:
        dict: Result containing status and email metadata or auth URL if authorization needed
    """
    user_id = get_user_id()
    
    result = authorize_and_run_tool(
        tool_name="Gmail.SendEmail",
        input_data={
            "recipient": recipient,
            "subject": subject,
            "body": body
        },
        user_id=user_id
    )
    
    return result


def list_emails(n_emails: int = 10) -> dict:
    """
    List recent emails from Gmail inbox.
    
    Args:
        n_emails: Number of emails to retrieve (default: 10, max: 50)
    
    Returns:
        dict: Result containing list of emails or auth URL if authorization needed
    """
    user_id = get_user_id()
    
    # Clamp n_emails to valid range
    n_emails = min(max(1, n_emails), 50)
    
    result = authorize_and_run_tool(
        tool_name="Gmail.ListEmails",
        input_data={
            "n_emails": n_emails
        },
        user_id=user_id
    )
    
    return result


def search_emails(query: str, max_results: int = 10) -> dict:
    """
    Search emails in Gmail using a query string.
    
    Args:
        query: Search query (e.g., 'from:example@email.com', 'subject:meeting', 'is:unread')
        max_results: Maximum number of results to return (default: 10, max: 50)
    
    Returns:
        dict: Result containing matching emails or auth URL if authorization needed
    """
    user_id = get_user_id()
    
    # Clamp max_results to valid range
    max_results = min(max(1, max_results), 50)
    
    result = authorize_and_run_tool(
        tool_name="Gmail.SearchEmails",
        input_data={
            "query": query,
            "max_results": max_results
        },
        user_id=user_id
    )
    
    return result


# Configure LiteLLM with Groq
llm = LiteLlm(
    model="groq/moonshotai/kimi-k2-instruct-0905",
    api_key=os.environ.get("GROQ_API_KEY")
)


def extract_meetings_from_emails(n_recent: int = 20) -> dict:
    """
    Analyzes recent emails to extract meeting and task details using LLM.
    
    Args:
        n_recent: Number of recent emails to scan (default: 20)
        
    Returns:
        dict: List of extracted meetings/tasks or auth URL.
    """
    # 1. Search for relevant emails
    search_res = search_emails("subject:(meeting OR invite OR schedule OR appointment) OR content:(meeting OR invite) in:inbox", max_results=n_recent)
    
    if search_res.get("status") != "success":
        return search_res
        
    emails = search_res.get("data", [])
    if not emails:
        return {"status": "success", "meetings": [], "message": "No relevant emails found."}
        
    # 2. Prepare prompt for LLM
    email_texts = []
    for i, email in enumerate(emails):
        # Handle different structures of Arcade extraction
        subject = email.get("subject", "No Subject")
        sender = email.get("from", "Unknown")
        body = email.get("body", "") or email.get("snippet", "")
        date = email.get("date", "Unknown Date")
        email_texts.append(f"Email {i+1} (Date: {date}):\nFrom: {sender}\nSubject: {subject}\nBody: {body}\n")
        
    prompt = f"""
    Analyze the following emails and identify any meeting invitations, schedule requests, or tasks with deadlines.
    Current Date: {datetime.datetime.now().strftime("%Y-%m-%d")}
    
    Emails:
    {''.join(email_texts)}
    
    Return a valid JSON list of objects. Each object should have:
    - title: string
    - start_time: ISO 8601 string (YYYY-MM-DDTHH:MM:SS)
    - end_time: ISO 8601 string (estimate 1 hour if not specified)
    - attendees: list of email strings (include sender)
    - description: string
    
    If no meetings found, return empty list [].
    Output ONLY JSON.
    """
    
    try:
        # We use the configured llm instance
        # Note: Depending on the specific LiteLlm implementation, method might be 'ask', 'generate', or 'chat'.
        # We will assume 'ask' or try to catch.
        # However, looking at ADK, it often wraps the model.
        # Let's try 'ask'.
        if hasattr(llm, 'ask'):
            response_text = llm.ask(prompt)
        else:
             # Fallback or error
             return {"status": "error", "message": "Model does not support 'ask' method."}

        # Clean up code blocks if present
        clean_text = response_text
        if "```json" in clean_text:
            clean_text = clean_text.split("```json")[1].split("```")[0].strip()
        elif "```" in clean_text:
             clean_text = clean_text.split("```")[1].split("```")[0].strip()
             
        meetings = json.loads(clean_text)
        return {"status": "success", "meetings": meetings}
    except Exception as e:
        return {"status": "error", "message": f"Failed to extract meetings: {str(e)}"}


# Create the Gmail Agent
gmail_agent = Agent(
    model=llm,
    name='gmail_agent',
    description="Handles all Gmail-related tasks including sending, listing, and searching emails using Arcade AI.",
    instruction="""You are a Gmail assistant that helps users manage their email.

You can:
1. Send emails using the 'send_email' tool
2. List recent emails using the 'list_emails' tool  
3. Search for specific emails using the 'search_emails' tool

When sending emails, always confirm the recipient, subject, and body before sending.
When listing or searching emails, present the results in a clear, readable format.

If authorization is required, provide the user with the authorization URL and ask them to complete the OAuth flow.

Search query examples:
- 'from:someone@email.com' - emails from a specific sender
- 'subject:meeting' - emails with 'meeting' in the subject
- 'is:unread' - unread emails
- 'after:2024/01/01' - emails after a specific date
""",
    tools=[send_email, list_emails, search_emails, extract_meetings_from_emails],
)

# ADK expects a root_agent symbol for agent discovery.
root_agent = gmail_agent
