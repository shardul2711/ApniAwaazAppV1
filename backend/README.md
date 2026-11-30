# Apni Awaaz — Backend API & Service Orchestrator

Backend for **Apni Awaaz** (आपली आवाज / अपनी आवाज़), a multilingual voice-first accessibility assistant for elderly users and individuals with disabilities.

---

## 1. Tech Stack

- **Python**: 3.11 / 3.12
- **Framework**: FastAPI + Uvicorn
- **Data & ORM**: PostgreSQL / SQLite (fallback), SQLAlchemy 2.0 (async), Alembic
- **Agent Orchestrator**: LangGraph
- **Tool Protocol**: Official Python MCP SDK (`mcp`)
- **HTTP Client**: HTTPX
- **Validation & Settings**: Pydantic v2 & `pydantic-settings`
- **Security**: Cryptography (Fernet symmetric token encryption at rest), Python-Jose (JWT)

---

## 2. Directory Layout

```
backend/
├── app/
│   ├── main.py                  # FastAPI entry point, lifespan, CORS, exception handlers
│   ├── api/                     # REST API route handlers
│   │   ├── health.py            # Health & readiness probes
│   │   ├── auth.py              # User session initialization
│   │   ├── chat.py              # Main /api/v1/chat/message endpoint
│   │   ├── actions.py           # Consequential action confirmation & device actions
│   │   ├── integrations.py      # Integration connection & status
│   │   └── activity.py          # Activity history log
│   ├── agent/                   # LangGraph assistant state machine
│   │   ├── state.py             # TypedDict assistant state
│   │   ├── graph.py             # Compiled LangGraph workflow
│   │   ├── nodes.py             # State transformation nodes
│   │   ├── intent_router.py     # 12 intent classifiers
│   │   ├── prompts.py           # Multilingual (Marathi, Hindi, English) prompts
│   │   └── confirmation.py      # Consequential action safety gate
│   ├── mcp/                     # Central MCP Client Manager
│   │   ├── client_manager.py    # Official MCP SDK Streamable HTTP transport
│   │   ├── tool_registry.py     # Schema inspection & tool allowlist
│   │   └── tool_executor.py     # Safe invocation with timeouts
│   ├── integrations/            # Domain service adapters
│   │   ├── instamart/           # Swiggy Instamart MCP client & service
│   │   ├── uber/                # Uber Rides Demand API adapter
│   │   └── namma_yatri/         # Namma Yatri open mobility adapter & handoff
│   ├── database/                # SQLAlchemy models & repositories
│   │   ├── models.py            # User, Conversation, Message, Action, Activity
│   │   ├── session.py           # Async engine & session factory
│   │   └── repositories.py      # Database query & mutation layers
│   ├── schemas/                 # Pydantic request & response contracts
│   └── core/                    # Configuration, security & logging
├── tests/                       # Pytest automated test suites
├── requirements.txt
├── pyproject.toml
└── .env.example
```

---

## 3. Local Development Setup

### A. Prerequisites
- Python 3.11+
- Virtual environment tool (`venv`)

### B. Setup & Activation

#### Windows (PowerShell):
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

#### macOS / Linux:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### C. Running with Docker Compose (Recommended)

From the project root:
```bash
docker compose up --build
```
This automatically starts:
1. **PostgreSQL 16**: Exposed on port `5432` with a persistent volume.
2. **FastAPI Backend**: Exposed on port `8000` with automatic table initialization.

### D. Running Locally (Direct Python)

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The interactive OpenAPI documentation will be available at:
`http://localhost:8000/docs`

---

## 4. Connecting Frontend to Backend

In `ApniAwaazApp/.env`:
- **Android Emulator**: `EXPO_PUBLIC_API_BASE_URL=http://10.0.2.2:8000`
- **Physical Device**: `EXPO_PUBLIC_API_BASE_URL=http://<YOUR_LAN_IP>:8000` (e.g. `http://192.168.1.15:8000`)
- **iOS Simulator / Web**: `EXPO_PUBLIC_API_BASE_URL=http://localhost:8000`
