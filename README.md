# 🤖 Personal AI Agent (مساعد ذكي شخصي)

A bilingual (Arabic/English) personal AI assistant built with Google ADK (Agent Development Kit) and multiple MCP integrations.

## ✅ Completed Features

### 📧 Email Agent (Gmail)
- Send and read emails via Gmail API
- Compose, reply, and manage inbox
- Uses Arcade.dev for Gmail MCP integration

### 📅 Calendar Agent (Google Calendar)
- Create, read, and manage calendar events
- Schedule meetings and appointments
- View upcoming events

### 💰 Finance Agent (Firefly III)
- Track income and expenses
- View account balances
- Categorize transactions
- Monthly spending summaries
- Budget management

### 🧠 Multi-Agent Architecture
- Root agent delegates to specialized sub-agents
- Bilingual support (Arabic/English)
- LLM integration via Groq and OpenRouter

## 🚧 Upcoming Features

### 🖼️ OCR Image Agent
- Extract text from images (Arabic/English)
- Process receipts and documents
- Extract data from invoices

### 🎨 Custom Web UI
- Modern React/Next.js interface
- Chat-based interaction
- Dashboard for all agents
- Dark mode support

## 🛠️ Tech Stack

- **Framework:** Google ADK (Agent Development Kit)
- **LLMs:** Groq (gpt-oss-120b), OpenRouter (Nemotron)
- **MCP Servers:**
  - Arcade.dev (Gmail, Calendar)
  - Firefly III MCP (Finance)
- **Finance Backend:** Firefly III
- **Language:** Python 3.13+

## 📁 Project Structure

```
project_ai_agent/
├── root_agent/          # Main orchestrator agent
├── gmail_agent/         # Email management
├── calendar_agent/      # Calendar management
├── finance_agent/       # Personal finance (Firefly III)
├── scripts/             # Utility scripts
└── .env                 # Configuration
```

## 🚀 Quick Start

```bash
# Install dependencies
uv sync

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Start Firefly III (for finance)
docker run -d -p 8080:8080 --name firefly-iii fireflyiii/core:latest

# Start the agent
adk web --port 9011
```

## 📝 Environment Variables

```env
GROQ_API_KEY=your-groq-key
OPENROUTER_API_KEY=your-openrouter-key
ARCADE_API_KEY=your-arcade-key
ARCADE_USER_ID=your-email
FIREFLY_III_BASE_URL=http://localhost:8080
FIREFLY_III_PAT=your-firefly-token
```

## 📄 License

MIT License
