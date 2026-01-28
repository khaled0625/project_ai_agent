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

### 💰 Finance Agent (ezBookkeeping)
- Track income and expenses
- View account balances
- Categorize transactions (Food, Drink, Transport, etc.)
- Built-in MCP support
- Receipt OCR scanning

### 🧠 Multi-Agent Architecture
- Root agent delegates to specialized sub-agents
- Bilingual support (Arabic/English)
- LLM integration via Groq and OpenRouter

## 🚧 Upcoming Features

### 🖼️ OCR Image Agent
- Extract text from images (Arabic/English)
- Process receipts and documents

### 🎨 Custom Web UI
- Modern React/Next.js interface
- Chat-based interaction

## 📋 Prerequisites

Before running the app, ensure you have:

| Requirement | Version | Installation |
|-------------|---------|--------------|
| Python | 3.13+ | [python.org](https://python.org) |
| uv | latest | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Docker | 20.0+ | [docker.com](https://docker.com) |

### API Keys Required

| Service | Purpose | Get Key |
|---------|---------|---------|
| OpenRouter | LLM for finance agent | [openrouter.ai](https://openrouter.ai) |
| Groq | LLM for root/gmail/calendar | [groq.com](https://console.groq.com) |
| Arcade.dev | Gmail & Calendar MCP | [arcade.dev](https://arcade.dev) |

## 🚀 Quick Start

### 1. Clone and Install

```bash
git clone https://github.com/khaled0625/project_ai_agent.git
cd project_ai_agent

# Install Python dependencies
uv sync
```

### 2. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit with your API keys
nano .env
```

### 3. Start ezBookkeeping (Finance Backend)

```bash
# Start ezBookkeeping with MCP enabled
docker run -d -p 8080:8080 --name ezbookkeeping \
  -e EBK_MCP_ENABLE_MCP=true \
  -v ~/.ezbookkeeping:/ezbookkeeping/data \
  mayswind/ezbookkeeping

# Open http://localhost:8080 and:
# 1. Create an account (username/password)
# 2. Go to User Settings → Security → Generate Token
# 3. Add token to .env as EZBOOKKEEPING_TOKEN
```

### 4. Start MCP Gateway (for Gmail/Calendar)

```bash
# In a separate terminal
docker mcp gateway run
```

### 5. Run the Agent

```bash
# Activate virtual environment
source .venv/bin/activate

# Start the ADK web server
adk web --port 9011

# Open http://localhost:9011 in your browser
```

## 📝 Environment Variables

Create a `.env` file with:

```env
# LLM Keys
GROQ_API_KEY=gsk_your_groq_key
OPENROUTER_API_KEY=sk-or-v1-your_openrouter_key

# Arcade.dev (Gmail & Calendar)
ARCADE_API_KEY=arc_your_arcade_key
ARCADE_USER_ID=your-email@gmail.com

# ezBookkeeping (Finance)
EZBOOKKEEPING_URL=http://localhost:8080
EZBOOKKEEPING_TOKEN=your_jwt_token_from_ezbookkeeping
```

## 📁 Project Structure

```
project_ai_agent/
├── root_agent/          # Main orchestrator agent
├── gmail_agent/         # Email management (Arcade MCP)
├── calendar_agent/      # Calendar management (Arcade MCP)
├── finance_agent/       # Personal finance (ezBookkeeping MCP)
├── scripts/             # Utility scripts
│   └── ezbookkeeping_add_data.py  # Add dummy data
├── .env                 # Configuration (create from .env.example)
└── README.md
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | Google ADK (Agent Development Kit) |
| LLMs | Groq (gpt-oss-120b), OpenRouter (Nemotron) |
| MCP Servers | Arcade.dev (Gmail, Calendar), ezBookkeeping (Finance) |
| Finance Backend | ezBookkeeping (Docker) |
| Language | Python 3.13+ |

## 💬 Usage Examples

| Task | Command |
|------|---------|
| Add expense | "Add coffee 17 SAR" |
| Check balance | "Show my account balances" |
| Send email | "Send email to ahmed@example.com about meeting tomorrow" |
| Create event | "Schedule meeting with team at 3pm tomorrow" |
| View calendar | "What's on my calendar this week?" |

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| MCP timeout | Restart ezBookkeeping: `docker restart ezbookkeeping` |
| Token expired | Generate new token in ezBookkeeping → User Settings → Security |
| Gmail auth | Re-authorize via Arcade.dev dashboard |

## 📄 License

MIT License
