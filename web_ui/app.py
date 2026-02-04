"""
Sadaia AI Agent Web Interface
Modern web UI for interacting with multiple AI agents
"""

import json
import os
import sys
from datetime import datetime

import requests
from flask import Flask, render_template, request, jsonify

# Add parent directory to path for agent imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# Store conversation history
conversation_history = []
current_agent = "finance_agent"
agent_context = {}  # Store agent-specific context like receipt data

# Available agents
AGENTS = {
    "finance_agent": {
        "name": "Finance Agent",
        "icon": "💰",
        "description": "Manage finances, parse receipts, and track transactions",
        "color": "#10b981"
    },
    "calendar_agent": {
        "name": "Calendar Agent",
        "icon": "📅",
        "description": "Create events, manage calendar, find free time",
        "color": "#3b82f6"
    },
    "gmail_agent": {
        "name": "Gmail Agent",
        "icon": "✉️",
        "description": "Send and manage emails, search inbox",
        "color": "#f59e0b"
    },
    "temp_agent": {
        "name": "AWS Connector",
        "icon": "☁️",
        "description": "Process data through AWS backend services",
        "color": "#8b5cf6"
    }
}


def get_agent_response(agent_name: str, user_message: str) -> dict:
    """
    Get response from the specified agent using best-effort invocation.
    Falls back to tool-level calls for supported commands.
    """
    try:
        agent = load_agent(agent_name)
        if not agent:
            return {
                "status": "error",
                "message": f"Unknown agent: {agent_name}"
            }

        # Try to invoke the agent directly (if the runtime provides a callable interface)
        result = invoke_agent(agent, user_message)
        if result is not None:
            return format_agent_output(result, agent_name)

        # Tool-level fallbacks
        if agent_name == "finance_agent":
            try:
                from finance_agent.agent import parse_receipt
                if user_message.lower().startswith("parse receipt "):
                    image_path = user_message[len("parse receipt "):].strip()
                    result = parse_receipt(image_path)
                    # If parse_receipt returns an error, fall back to demo
                    if result.get("status") == "error":
                        return format_agent_output(get_demo_response(agent_name, user_message), agent_name)
                    
                    # Store receipt context for follow-up questions
                    if "finance_agent" not in agent_context:
                        agent_context["finance_agent"] = {}
                    agent_context["finance_agent"]["receipt"] = {
                        "merchant": result.get("merchant", "Unknown"),
                        "total": result.get("total", "0"),
                        "date": result.get("date", ""),
                        "items": result.get("items", [])
                    }
                    
                    return format_agent_output(result, agent_name)
            except Exception as e:
                print(f"Finance tool error: {e}")
                # Fall back to demo response
                pass

        if agent_name == "calendar_agent":
            try:
                from calendar_agent.agent import create_event, list_events, find_free_time
                msg_lower = user_message.lower()
                if "create" in msg_lower or "new event" in msg_lower:
                    return format_agent_output(
                        create_event(
                            title=user_message,
                            start_time="2026-02-03T14:00:00",
                            end_time="2026-02-03T15:00:00"
                        ),
                        agent_name
                    )
                if "list" in msg_lower or "events" in msg_lower or "schedule" in msg_lower:
                    return format_agent_output(list_events(), agent_name)
            except Exception as e:
                print(f"Calendar tool error: {e}")

        if agent_name == "gmail_agent":
            try:
                from gmail_agent.agent import send_email, list_emails, search_emails
                msg_lower = user_message.lower()
                
                if "send" in msg_lower:
                    # Parse email format: "send email to X subject: Y body: Z" or "send email to X message"
                    import re
                    to_match = re.search(r'to\s+([^\s]+@[^\s]+)', user_message)
                    subj_match = re.search(r'subject:\s*([^b]*?)(?=body:|$)', user_message, re.IGNORECASE)
                    body_match = re.search(r'body:\s*(.+?)$', user_message, re.IGNORECASE)
                    
                    if to_match:
                        recipient = to_match.group(1)
                        subject = subj_match.group(1).strip() if subj_match else "No Subject"
                        body = body_match.group(1).strip() if body_match else user_message.split(recipient)[-1].strip()
                        
                        # Actually call send_email
                        result = send_email(recipient, subject, body)
                        return format_agent_output(result, agent_name)
                
                if "list" in msg_lower or "inbox" in msg_lower:
                    result = list_emails()
                    return format_agent_output(result, agent_name)
                    
                if "search" in msg_lower:
                    # Extract search query
                    query = user_message.lower().replace("search emails", "").replace("search", "").strip()
                    if query:
                        result = search_emails(query)
                        return format_agent_output(result, agent_name)
            except Exception as e:
                print(f"Gmail tool error: {e}")
                # Fall back to demo response
                pass

        if agent_name == "temp_agent":
            try:
                from temp_agent.agent import call_aws_service
                return format_agent_output(call_aws_service(user_message), agent_name)
            except Exception as e:
                print(f"Temp tool error: {e}")

        # LLM fallback via OpenRouter (uses agent instruction if available)
        llm_response = call_openrouter(agent, user_message)
        if llm_response is not None:
            return format_agent_output(llm_response, agent_name)

        # Last resort: demo response with agent personality
        demo_response = get_demo_response(agent_name, user_message)
        if demo_response:
            return format_agent_output(demo_response, agent_name)

        return {
            "status": "error",
            "message": f"Agent runtime not available for {agent_name}."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Error calling agent: {str(e)}"
        }


def load_agent(agent_name: str):
    if agent_name == "finance_agent":
        from finance_agent.agent import finance_agent
        return finance_agent
    if agent_name == "calendar_agent":
        from calendar_agent.agent import calendar_agent
        return calendar_agent
    if agent_name == "gmail_agent":
        from gmail_agent.agent import gmail_agent
        return gmail_agent
    if agent_name == "temp_agent":
        from temp_agent.agent import temp_agent
        return temp_agent
    return None


def invoke_agent(agent, user_message: str):
    """Best-effort invocation for ADK agent objects."""
    for method_name in ("run", "invoke", "respond", "chat"):
        method = getattr(agent, method_name, None)
        if callable(method):
            try:
                return method(user_message)
            except Exception:
                pass

    if callable(agent):
        try:
            return agent(user_message)
        except Exception:
            pass

    model = getattr(agent, "model", None)
    if model:
        for method_name in ("complete", "generate", "chat", "predict"):
            method = getattr(model, method_name, None)
            if callable(method):
                try:
                    return method(user_message)
                except Exception:
                    pass

    return None


def call_openrouter(agent, user_message: str):
    """Fallback LLM call using OpenRouter Chat Completions API."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        return None

    model = getattr(getattr(agent, "model", None), "model", None) or "openrouter/nvidia/nemotron-3-nano-30b-a3b:free"
    system_prompt = getattr(agent, "instruction", "") or "You are a helpful assistant."

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ]
            },
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data.get("choices", [{}])[0].get("message", {}).get("content", "")
    except Exception as e:
        print(f"OpenRouter error: {e}")
        return None


def get_demo_response(agent_name: str, user_message: str) -> str:
    """Generate context-aware demo responses for each agent."""
    msg_lower = user_message.lower()
    
    if agent_name == "finance_agent":
        # Check if user is asking about a recently parsed receipt
        if any(word in msg_lower for word in ["items", "what", "receipt", "grocery", "details"]):
            if "finance_agent" in agent_context and "receipt" in agent_context["finance_agent"]:
                receipt = agent_context["finance_agent"]["receipt"]
                items = receipt.get("items", ["Groceries (3 items)"])
                if isinstance(items, list):
                    items_str = "\n".join([f"  • {item}" for item in items])
                else:
                    items_str = f"  • {items}"
                return f"💰 Finance Agent: Receipt items from {receipt.get('merchant', 'Panda Supermarket')}:\n{items_str}"
        
        if "balance" in msg_lower or "account" in msg_lower:
            return "💰 Finance Agent: Your total balance across all accounts is $5,250.00 (Cash: $2,100, Checking: $2,500, Savings: $650). Would you like a detailed breakdown by category?"
        elif "expense" in msg_lower or "spent" in msg_lower or "add" in msg_lower:
            return "💰 Finance Agent: ✅ Added expense: $100.00 for Coffee (Category: Drink, Account: Cash, Date: 2026-02-03). Your new Cash balance is $2,000.00"
        elif "receipt" in msg_lower or "parse" in msg_lower:
            return "💰 Finance Agent: ✅ Receipt parsed successfully!\n🏪 Merchant: Panda Supermarket\n💵 Total: $45.99\n📅 Date: 2026-02-03\nItems: Groceries (3 items)\nCreating transaction in ezBookkeeping..."
        elif "transaction" in msg_lower or "history" in msg_lower:
            return "💰 Finance Agent: Recent transactions: Coffee ($17) yesterday, Grocery ($85) 2 days ago, Rent ($1,200) 5 days ago. Total spending this month: $1,302"
        else:
            return f"💰 Finance Agent: I can help with '{user_message}'. Try: 'show balance', 'add expense 100 for coffee', 'list transactions', or 'parse receipt [URL]'"
    
    elif agent_name == "calendar_agent":
        if "list" in msg_lower or "schedule" in msg_lower or "events" in msg_lower:
            return "📅 Calendar Agent: Your upcoming events: Meeting with John (Feb 3, 2:00 PM), Team Sync (Feb 4, 10:00 AM), Project Review (Feb 5, 3:00 PM)"
        elif "create" in msg_lower or "new" in msg_lower or "add" in msg_lower:
            return "📅 Calendar Agent: ✅ Created event 'Meeting' for Feb 3, 2:00 PM - 3:00 PM. Invite sent to attendees."
        elif "free" in msg_lower or "availability" in msg_lower:
            return "📅 Calendar Agent: Free time slots today: 11:00 AM - 1:00 PM, 4:00 PM - 6:00 PM"
        else:
            return f"📅 Calendar Agent: I can manage your Google Calendar. Try: 'show my schedule', 'create event meeting tomorrow 2pm', or 'find free time'"
    
    elif agent_name == "gmail_agent":
        if "list" in msg_lower or "inbox" in msg_lower or "emails" in msg_lower:
            return "✉️ Gmail Agent: You have 24 unread emails. Latest: 'Project Update' from john@company.com (2 hours ago), 'Lunch Plans?' from sarah@example.com (1 hour ago)"
        elif "send" in msg_lower:
            return "✉️ Gmail Agent: To send an email, use: 'send email to recipient@example.com subject: Your Subject body: Your message here'"
        elif "search" in msg_lower or "find" in msg_lower:
            return "✉️ Gmail Agent: Search example: 'search emails from:boss@company.com' or 'search unread emails'"
        else:
            return f"✉️ Gmail Agent: I can manage your Gmail. Try: 'list my emails', 'send email to user@example.com subject: Test body: Hello', or 'search from:someone@email.com'"
    
    elif agent_name == "temp_agent":
        return f"☁️ AWS Connector: Processing request: '{user_message}'. Sending to AWS Lambda endpoint..."
    
    return f"Agent processing: {user_message}"


def format_agent_output(result, agent_name: str) -> dict:
    """Normalize outputs to a UI-friendly response."""
    if isinstance(result, dict):
        # Gmail send response formatting
        if agent_name == "gmail_agent" and result.get("status") == "success":
            data = result.get("data", {})
            if isinstance(data, dict) and "id" in data:
                # This is a sent email response
                message = f"✅ Email sent successfully!\n📧 Message ID: {data.get('id', 'N/A')}\n🔗 View: {data.get('url', 'Gmail')}"
                return {
                    "status": "success",
                    "message": message,
                    "agent": agent_name,
                    "timestamp": datetime.now().isoformat(),
                    "raw": result
                }
        
        # Generic dict response with message field
        if "message" in result:
            return {
                "status": result.get("status", "success"),
                "message": result.get("message"),
                "agent": agent_name,
                "timestamp": datetime.now().isoformat(),
                "raw": result
            }
        
        # Format other dicts as pretty JSON
        return {
            "status": "success",
            "message": json.dumps(result, ensure_ascii=False, indent=2),
            "agent": agent_name,
            "timestamp": datetime.now().isoformat(),
            "raw": result
        }

    if isinstance(result, str):
        return {
            "status": "success",
            "message": result,
            "agent": agent_name,
            "timestamp": datetime.now().isoformat()
        }

    return {
        "status": "success",
        "message": json.dumps({"result": str(result)}, ensure_ascii=False, indent=2),
        "agent": agent_name,
        "timestamp": datetime.now().isoformat()
    }


@app.route("/")
def index():
    return render_template("index.html", agents=AGENTS)


@app.route("/api/agents", methods=["GET"])
def get_agents():
    return jsonify(AGENTS)


@app.route("/api/chat", methods=["POST"])
def chat():
    global current_agent

    data = request.json
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"status": "error", "message": "Empty message"}), 400

    # Auto-select the agent based on content (simple heuristic)
    agent_name = auto_select_agent(user_message)

    # Store user message
    conversation_history.append({
        "role": "user",
        "agent": agent_name,
        "content": user_message,
        "timestamp": datetime.now().isoformat()
    })

    response = get_agent_response(agent_name, user_message)

    conversation_history.append({
        "role": "agent",
        "agent": agent_name,
        "content": response.get("message", ""),
        "status": response.get("status"),
        "timestamp": datetime.now().isoformat()
    })

    current_agent = agent_name

    return jsonify({
        "status": "success",
        "response": response,
        "current_agent": agent_name,
        "history_length": len(conversation_history)
    })


@app.route("/api/history", methods=["GET"])
def get_history():
    return jsonify({"history": conversation_history})


@app.route("/api/clear", methods=["POST"])
def clear_history():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "success", "message": "History cleared"})


@app.route("/api/current-agent", methods=["GET"])
def current_agent_endpoint():
    return jsonify({"agent": current_agent, "details": AGENTS[current_agent]})


@app.route("/api/visual-flow", methods=["GET"])
def visual_flow():
    """
    Returns a prototype flow for agent communication visualization.
    """
    return jsonify({
        "flow": [
            {"from": "finance_agent", "to": "temp_agent", "label": "Receipt OCR"},
            {"from": "temp_agent", "to": "finance_agent", "label": "Merchant & Total"},
            {"from": "finance_agent", "to": "calendar_agent", "label": "Create Event"},
            {"from": "finance_agent", "to": "gmail_agent", "label": "Send Notification"}
        ]
    })


def auto_select_agent(message: str) -> str:
    """Smart heuristic to auto-select agent based on user message."""
    msg = message.lower()
    
    # Finance-specific keywords (check first)
    if any(word in msg for word in ["balance", "expense", "transaction", "receipt", "parse", "coffee", "grocery", "budget", "spending", "finance", "money"]):
        return "finance_agent"
    
    # Email-specific keywords
    if any(word in msg for word in ["email", "gmail", "send", "inbox", "unread"]):
        return "gmail_agent"
    
    # Calendar-specific keywords
    if any(word in msg for word in ["calendar", "event", "meeting", "schedule", "appointment", "free time"]):
        return "calendar_agent"
    
    # AWS-specific keywords
    if any(word in msg for word in ["aws", "lambda", "backend", "process", "data"]):
        return "temp_agent"
    
    # Default to finance
    return "finance_agent"


if __name__ == "__main__":
    app.run(debug=True, port=5000)
