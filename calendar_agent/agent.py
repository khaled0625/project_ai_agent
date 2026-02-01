"""
Calendar Sub-Agent using Arcade AI

This agent provides Google Calendar functionality through Arcade AI's hosted tools.
Supports creating events, listing events, and finding free time slots.
"""

import os
from arcadepy import Arcade
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm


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
            "message": f"Please authorize Calendar access by visiting this URL: {auth_response.url}",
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


# Calendar Tool Functions

def create_event(title: str, start_time: str, end_time: str, description: str = "", attendees: list[str] = None) -> dict:
    """
    Create a new calendar event.
    
    Args:
        title: Title of the event
        start_time: Start time in ISO format (e.g. '2023-12-25T10:00:00')
        end_time: End time in ISO format (e.g. '2023-12-25T11:00:00')
        description: Description of the event
        attendees: List of email addresses to invite
        
    Returns:
        dict: Result containing event details or auth URL
    """
    user_id = get_user_id()
    
    input_data = {
        "summary": title,
        "start_datetime": start_time,
        "end_datetime": end_time,
        "description": description
    }
    
    if attendees:
        input_data["attendees"] = attendees
    
    return authorize_and_run_tool(
        tool_name="GoogleCalendar.CreateEvent",
        input_data=input_data,
        user_id=user_id
    )


def list_events(limit: int = 10, days_ahead: int = 30) -> dict:
    """
    List upcoming calendar events.
    
    Args:
        limit: Maximum number of events to list (default: 10)
        days_ahead: Number of days ahead to search (default: 30)
        
    Returns:
        dict: List of events or auth URL
    """
    user_id = get_user_id()
    
    import datetime
    now = datetime.datetime.now()
    # min_end_datetime: only events ending after now
    min_end = now.isoformat()
    # max_start_datetime: only events starting before X days from now
    max_start = (now + datetime.timedelta(days=days_ahead)).isoformat()
    
    return authorize_and_run_tool(
        tool_name="GoogleCalendar.ListEvents",
        input_data={
            "max_results": limit,
            "single_events": True,
            "order_by": "startTime",
            "min_end_datetime": min_end,
            "max_start_datetime": max_start
        },
        user_id=user_id
    )


def find_free_time(start_time: str, end_time: str) -> dict:
    """
    Find free time slots within a given range.
    
    Args:
        start_time: Start of the search window (ISO format)
        end_time: End of the search window (ISO format)
        
    Returns:
        dict: List of free time slots or auth URL
    """
    user_id = get_user_id()
    
    return authorize_and_run_tool(
        tool_name="GoogleCalendar.FindFreeTimes",
        input_data={
            "time_min": start_time,
            "time_max": end_time
        },
        user_id=user_id
    )


# Configure LiteLLM with Groq for the sub-agent
llm = LiteLlm(
    model="groq/moonshotai/kimi-k2-instruct-0905",
    api_key=os.environ.get("GROQ_API_KEY")
)


# Create the Calendar Agent
calendar_agent = Agent(
    model=llm,
    name='calendar_agent',
    description="Handles Google Calendar tasks including creating events, listing schedule, and finding free time.",
    instruction="""You are a Calendar assistant that helps users manage their schedule.

You can:
1. Create new events using 'create_event'
2. List upcoming events using 'list_events'
3. Find free time slots using 'find_free_time'

When creating events, ensure you have the title, start time, and end time.
Dates should be in ISO format (YYYY-MM-DDTHH:MM:SS) if possible, or relative to the current time.

If authorization is required, provide the user with the authorization URL.
""",
    tools=[create_event, list_events, find_free_time],
)

# ADK expects a root_agent symbol for agent discovery.
root_agent = calendar_agent
