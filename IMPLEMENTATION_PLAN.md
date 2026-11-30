# Implementation Plan: Apni Awaaz Complete Backend

**Project:** Apni Awaaz — Your Voice, Your Independence  
**Backend Location:** `ApniAwaazApp/backend/`  
**Execution Strategy:** Sequential, phased delivery with isolated testing at each step.

---

## Phase Overview

```mermaid
flowchart TD
    P0[Phase 0: Project Audit & Planning] --> P1[Phase 1: Backend Foundation, DB & Core API]
    P1 --> P2[Phase 2: LangGraph Assistant & Intent Router]
    P2 --> P3[Phase 3: Swiggy Instamart MCP Integration]
    P3 --> P4[Phase 4: Android Device Action Bridge]
    P4 --> P5[Phase 5: Uber Ride Adapter]
    P5 --> P6[Phase 6: Namma Yatri Adapter & Handoff]
    P6 --> P7[Phase 7: Frontend Integration & Verification]
```

---

## Phase 0: Project Audit & Planning (Current)
- **Goal:** Comprehensive codebase audit, requirements cross-referencing, and architecture specification.
- **Deliverables:**
  - `PROJECT_AUDIT.md` (Frontend audit, backend tech stack, security rules).
  - `IMPLEMENTATION_PLAN.md` (Detailed phase-by-phase implementation map).
  - `IMPLEMENTATION_STATUS.md` (Live progress tracking dashboard).

---

## Phase 1: Backend Foundation, Database & Core API
- **Goal:** Set up isolated `backend/` directory, virtual environment configuration, FastAPI application, PostgreSQL database models, Alembic migrations, and core health/auth/activity routes.
- **Deliverables:**
  - `backend/requirements.txt` & `backend/pyproject.toml`
  - `backend/.env.example` & `backend/.gitignore`
  - `backend/app/main.py`: FastAPI app with CORS middleware, lifespan handling, and OpenAPI configuration.
  - `backend/app/core/`: `config.py` (Pydantic Settings), `security.py` (Fernet token encryption, JWT), `logging.py`, `exceptions.py`.
  - `backend/app/database/`: `session.py` (SQLAlchemy 2.0 async/sync engine with PostgreSQL & SQLite fallback), `models.py` (User, Conversation, Message, UserPreference, IntegrationConnection, PendingAction, ActivityHistory), `repositories.py`.
  - `backend/app/schemas/`: `common.py`, `chat.py`, `actions.py`, `integrations.py`.
  - `backend/app/api/`: `health.py`, `auth.py`, `activity.py`, `integrations.py`.
  - `backend/tests/`: Initial configuration and database model tests.

---

## Phase 2: LangGraph Assistant & Intent Routing
- **Goal:** Build the central conversational orchestrator using LangGraph with multilingual language identification (Hindi, Marathi, English) and intent extraction.
- **Deliverables:**
  - `backend/app/agent/state.py`: TypedDict state definition (`AssistantState`) containing messages, language, detected intent, extracted entities, pending action, validation errors, and final response.
  - `backend/app/agent/intent_router.py`: Robust router covering 12 intent categories:
    - `grocery_search`, `grocery_cart`, `grocery_checkout`, `grocery_order_tracking`
    - `ride_estimate`, `ride_booking`
    - `contact_lookup`, `initiate_call`, `save_call_note`
    - `view_activity_history`, `general_conversation`, `unsupported_request`
  - `backend/app/agent/prompts.py`: Calm, respectful prompts in Marathi, Hindi, and English designed specifically for elderly interactions.
  - `backend/app/agent/confirmation.py`: Consequential action gate ensuring purchases, rides, and calls require explicit pending actions.
  - `backend/app/agent/nodes.py`: Graph node functions (detect language, load context, route intent, validate entities, check provider availability, draft action, generate spoken response).
  - `backend/app/agent/graph.py`: Compiled LangGraph state machine with configurable LLM provider (Ollama / Local / Cloud).
  - `backend/app/api/chat.py`: `POST /api/v1/chat/message`.
  - Automated tests for intent classification and multilingual handling.

---

## Phase 3: Swiggy Instamart MCP Integration
- **Goal:** Central MCP client manager using the official Python MCP SDK connected to the official Swiggy Instamart MCP endpoint (`https://mcp.swiggy.com/im`).
- **Deliverables:**
  - `backend/app/mcp/client_manager.py`: Central MCP client manager supporting Streamable HTTP / SSE transport, session lifecycle, token injection, reconnection, and error handling.
  - `backend/app/mcp/tool_registry.py`: Allowlist tool registry validating schema arguments against allowed operations (`search_items`, `get_item_details`, `add_to_cart`, `get_cart`, `checkout_draft`, `track_order`).
  - `backend/app/mcp/tool_executor.py`: Safe tool invocation with timeouts and result parsing.
  - `backend/app/integrations/instamart/`: `client.py`, `service.py`, `schemas.py` handling OAuth token lifecycle, re-validation of prices and stock before checkout, and conversion to frontend food schemas.
  - Automated unit and integration tests with mocked MCP responses.

---

## Phase 4: Android Device Action Bridge
- **Goal:** Implement typed device action requests dispatched from FastAPI to the React Native frontend for native Android execution.
- **Deliverables:**
  - `backend/app/schemas/actions.py`: Typed action contracts (`open_dialer`, `contact_lookup`, `save_call_note`).
  - `backend/app/services/action_service.py`: Pending action lifecycle manager with expiration, idempotency key checks, audit trails, and status transitions.
  - `backend/app/api/actions.py`:
    - `POST /api/v1/actions/confirm`
    - `GET /api/v1/actions/pending`
    - `POST /api/v1/device-actions/result`
  - Automated tests for action confirmation, idempotency protection, and expiration.

---

## Phase 5: Uber Ride Adapter
- **Goal:** Implement the Uber mobility adapter according to official third-party rides demand documentation.
- **Deliverables:**
  - `backend/app/integrations/uber/schemas.py`: Coordinate representations, product estimates (Uber Go, Uber Auto, Premier), fare ranges, and ETAs.
  - `backend/app/integrations/uber/adapter.py`: Authorized API adapter for fare estimates.
  - `backend/app/integrations/uber/service.py`: Integration into LangGraph ride intent flows. Clearly marks booking as estimate-only or handoff when full booking access is restricted.
  - Automated tests for estimate calculation and pickup/destination validation.

---

## Phase 6: Namma Yatri Adapter & Handoff
- **Goal:** Implement the Namma Yatri open mobility adapter and explicit handoff.
- **Deliverables:**
  - `backend/app/integrations/namma_yatri/schemas.py`: Auto Rickshaw estimate structures.
  - `backend/app/integrations/namma_yatri/adapter.py`: Adapter interface for ride estimate, status, and deep-link generation.
  - `backend/app/integrations/namma_yatri/service.py`: Transparent handoff generation when partner API keys are not directly provisioned.
  - Automated tests verifying correct fallback and refusal to invent fake driver/vehicle data.

---

## Phase 7: Frontend Integration, Full Tests & Documentation
- **Goal:** Connect React Native frontend to the new FastAPI backend, run comprehensive end-to-end tests, verify zero regression on the existing UI, and finalize documentation.
- **Deliverables:**
  - `src/services/api/BackendApiClient.ts`: Frontend client calling `/api/v1` routes with configurable `EXPO_PUBLIC_API_BASE_URL` (Android emulator `10.0.2.2:8000`, LAN IP for physical device, localhost fallback).
  - Update `app/(tabs)/voice.tsx` and `app/(tabs)/index.tsx` to route Wispr Flow text to the real backend while falling back gracefully to mock mode if offline.
  - Updated `API_CONTRACT.md` reflecting production endpoints.
  - `backend/README.md` with complete setup instructions, run commands, and environment variable documentation.
  - `IMPLEMENTATION_STATUS.md` finalized with all test results and verified capabilities.
