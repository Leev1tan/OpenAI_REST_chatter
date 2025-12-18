# 🤖 OpenAI Chat REST API

A REST API for chatting with OpenAI models, featuring conversation history, token tracking, and cost calculation.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

- **💬 Conversation History** — Full message tracking per session
- **📊 Token Tracking** — Extracted from OpenAI API responses
- **💰 Cost Calculation** — Real-time pricing for 45+ models
- **🎨 Modern Chat UI** — Dark theme with glassmorphism
- **🧪 Demo Mode** — Test without API credits
- **🔄 Database Swap** — SQLite or PostgreSQL

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/yourusername/Rest_Openai_Chat.git
cd Rest_Openai_Chat

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your OPENAI_API_KEY

# Run the server
python -m uvicorn main:app --reload

# Open http://localhost:8000
```

## 🧪 Demo Mode

Test the entire app without OpenAI API credits:

```env
DEMO_MODE=true
```

Mock responses simulate realistic token counts and costs.

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/sessions` | Create new chat session |
| `GET` | `/sessions` | List all sessions |
| `GET` | `/sessions/{id}` | Get session with history + cost |
| `POST` | `/sessions/{id}/messages` | Send message, get AI response |
| `DELETE` | `/sessions/{id}` | Delete session |
| `DELETE` | `/sessions/{id}/messages` | Clear messages only |
| `GET` | `/models` | List models with pricing |
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Swagger UI |

## 💵 Model Pricing

<details>
<summary>View all 45+ supported models</summary>

| Model | Input $/1M | Output $/1M |
|-------|-----------|------------|
| gpt-5-nano | $0.05 | $0.40 |
| gpt-5-mini | $0.25 | $2.00 |
| gpt-5 | $1.25 | $10.00 |
| gpt-5.1 | $1.25 | $10.00 |
| gpt-5.2 | $1.75 | $14.00 |
| gpt-4.1-nano | $0.10 | $0.40 |
| gpt-4.1-mini | $0.40 | $1.60 |
| gpt-4o-mini | $0.15 | $0.60 |
| gpt-4o | $2.50 | $10.00 |
| o3-mini | $1.10 | $4.40 |
| o3 | $2.00 | $8.00 |
| o1-mini | $1.10 | $4.40 |
| o1 | $15.00 | $60.00 |
| ... and 30+ more |

</details>

## 🗄️ Database

Default: **SQLite** (zero config)

Switch to **PostgreSQL**:
```env
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## 📁 Project Structure

```
├── main.py                  # FastAPI entry
├── config.py                # Settings + pricing
├── database.py              # SQLAlchemy setup
├── models.py                # DB models
├── schemas.py               # Pydantic schemas
├── routers/chat.py          # API endpoints
├── services/openai_service.py
├── static/
│   ├── index.html           # Chat UI
│   ├── style.css            # Styling
│   └── app.js               # Frontend
├── requirements.txt
└── .env.example
```

## 📋 Requirements

- Python 3.10+
- FastAPI
- SQLAlchemy
- OpenAI Python SDK
- Uvicorn

## 📄 License

MIT
