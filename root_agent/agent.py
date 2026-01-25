import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Import sub-agents
from gmail_agent import gmail_agent
from calendar_agent import calendar_agent


# Configure LiteLLM with Groq
llm = LiteLlm(
    model="groq/moonshotai/kimi-k2-instruct-0905",
    api_key=os.environ.get("GROQ_API_KEY")
)


# Mock tool implementation
def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city."""
    import datetime
    
    # Get current time (in real app, you'd use a timezone library)
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    return {"status": "success", "city": city, "time": current_time}


root_agent = Agent(
    model=llm,
    name='root_agent',
    description="A helpful assistant that can tell time, manage emails, and schedule meetings.",
    instruction="""You are a helpful assistant with multiple capabilities:

1. Time queries: Use the 'get_current_time' tool to tell the current time in cities.
2. Email tasks: Delegate to the gmail_agent for any email-related tasks like sending, listing, or searching emails, and extracting meetings from emails.
3. Calendar tasks: Delegate to the calendar_agent for scheduling events, listing events, or finding free time.

Workflow for "Check emails and add meetings to calendar":
1. Ask 'gmail_agent' to 'extract_meetings_from_emails'.
2. Receive the list of meetings.
3. For each meeting found, ask 'calendar_agent' to 'create_event' with the details.

When users ask about emails, delegate to the gmail_agent sub-agent.
When users ask about calendar/schedule, delegate to the calendar_agent sub-agent.""",
    tools=[get_current_time],
    sub_agents=[gmail_agent, calendar_agent],
)

