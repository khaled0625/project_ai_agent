import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Import sub-agents
from gmail_agent import gmail_agent
from calendar_agent import calendar_agent
from finance_agent import finance_agent


# Configure LiteLLM with Groq
llm = LiteLlm(
    model="groq/openai/gpt-oss-120b",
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
    description="A bilingual assistant with email, calendar, and finance capabilities.",
    instruction="""أنت مساعد ذكي ثنائي اللغة (عربي/إنجليزي).

## أدواتك:
1. get_current_time - للاستعلام عن الوقت
2. gmail_agent - للبريد الإلكتروني
3. calendar_agent - للتقويم
4. finance_agent - للمالية والميزانية

## Tools:
1. get_current_time - Time queries
2. gmail_agent - Email tasks
3. calendar_agent - Calendar/schedule tasks
4. finance_agent - Personal finance, transactions, budgeting with Firefly III

## Finance Tasks:
Delegate to finance_agent for:
- Viewing transactions
- Checking account balances
- Spending analysis by category
- Monthly summaries
- Budget management

Example: "كم صرفت على الطعام؟" → delegate to finance_agent""",
    tools=[get_current_time],
    sub_agents=[gmail_agent, calendar_agent, finance_agent],
)

