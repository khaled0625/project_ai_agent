"""
Session management utilities for the ADK agent.

This module provides helper functions for managing conversation sessions
and interacting with the agent programmatically.
"""

from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types


# Create session service for managing conversations
session_service = InMemorySessionService()

# App configuration
APP_NAME = "adk_all_for_one"


async def create_session(user_id: str, session_id: str | None = None) -> str:
    """
    Create a new conversation session.
    
    Args:
        user_id: Unique identifier for the user
        session_id: Optional custom session ID (auto-generated if not provided)
        
    Returns:
        The session ID
    """
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id
    )
    return session.id


async def call_agent_async(
    query: str, 
    runner: Runner, 
    user_id: str, 
    session_id: str
) -> str:
    """
    Send a query to the agent and return the response.
    
    Args:
        query: The user's message
        runner: The ADK Runner instance
        user_id: User identifier
        session_id: Session identifier
        
    Returns:
        The agent's response text
    """
    # Prepare the user's message in ADK format
    content = types.Content(role='user', parts=[types.Part(text=query)])
    
    final_response_text = "Agent did not produce a final response."
    
    # Run the agent and collect the final response
    async for event in runner.run_async(
        user_id=user_id, 
        session_id=session_id, 
        new_message=content
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response_text = event.content.parts[0].text
            elif event.actions and event.actions.escalate:
                final_response_text = f"Agent escalated: {event.error_message or 'No message.'}"
            break
    
    return final_response_text


def create_runner(agent) -> Runner:
    """
    Create a Runner instance for the given agent.
    
    Args:
        agent: The ADK Agent to run
        
    Returns:
        Configured Runner instance
    """
    return Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service
    )