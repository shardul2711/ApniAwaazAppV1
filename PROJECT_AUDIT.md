# Project Audit: Apni Awaaz Backend & Service Boundaries

**Date:** 2026-11-30  
**Product:** Apni Awaaz — Your Voice, Your Independence  
**Target Platform:** React Native Expo (Android-first) + Python FastAPI Backend  

---

## 1. Existing Frontend Codebase Audit

### A. Directory Structure
The existing repository contains a clean, modular React Native Expo application:
- `app/`: Expo Router tabs (`(tabs)/index.tsx`, `(tabs)/voice.tsx`, `(tabs)/medicine.tsx`, `(tabs)/family.tsx`, `(tabs)/help.tsx`) and modal/flow screens (`rides.tsx`, `groceries.tsx`, `activity.tsx`, `login.tsx`, `signup.tsx`, `setup.tsx`).
- `src/components/`: Accessible UI components with high-contrast, large touch targets, tactile switches, status badges, and the central `VoiceOrb`.
- `src/i18n/`: Comprehensive trilingual localization in Marathi (`mr.ts`), Hindi (`hi.ts`), and English (`en.ts`).
- `src/services/`:
  - `speech/SpeechService.ts`: Local TTS via Expo Speech.
  - `api/MockApiClient.ts`: Client-side intent parser (`parseVoiceIntent`), mock catalogs for food, medicine, ride estimates, and contacts.
- `src/store/useAppStore.ts`: Lightweight Zustand state store holding user preferences, conversation history, pending actions, cart items, reminders, and activity logs.
- `src/types/index.ts`: Strongly typed domain models for users, actions, rides, groceries, medicines, contacts, and activity items.

### B. Voice Input & Wispr Flow Integration
- Wispr Flow (`com.wispr.flowapp`) runs as an OS-level floating overlay using Android's `AccessibilityService`.
- Both `app/(tabs)/voice.tsx` (dedicated voice tab) and `app/(tabs)/index.tsx` (home recovery state 6) feature standard accessible `TextInput` fields with `editable={true}`, `selectTextOnFocus={false}`, and `keyboardShouldPersistTaps="handled"`.
- When the user focuses the text input, the keyboard opens and Wispr Flow's floating bubble allows dictation in Hindi, Marathi, or English.
- Transcribed text is placed directly into the `TextInput`.
- In the current frontend, submitting this text calls client-side `parseVoiceIntent` synchronously.
- **Backend Bridge Requirement:** The frontend must submit this final text to the FastAPI backend at `POST /api/v1/chat/message`. No live audio recording, WebSockets, or private Wispr reverse engineering will be added.

---

## 2. Backend Requirements & Architecture Analysis

### A. Non-Negotiable Directory Boundary
All backend code will reside exclusively in:
`ApniAwaazApp/backend/`
- Independent `pyproject.toml`, `requirements.txt`, `.env.example`, `alembic/`, and `tests/`.
- No Python virtual environments or files inside frontend `node_modules/` or `src/`.
- Independent execution: Frontend via `npx expo start`, backend via `uvicorn app.main:app`.

### B. Core Technology Stack
- **Python Version:** Python 3.12 (compatible with Python 3.11+).
- **Web Framework:** FastAPI with Uvicorn server and Pydantic v2 schemas.
- **Database & ORM:** PostgreSQL with SQLAlchemy 2.0 (async/sync session abstraction supporting SQLite fallback for offline local testing) and Alembic for schema migrations.
- **Orchestration:** LangGraph state machine with configurable LLM provider (Ollama for local development, OpenAI/Gemini/Anthropic compatible interfaces).
- **MCP Client:** Official Python MCP SDK (`mcp`) with streamable HTTP transport, tool registry allowlist, and runtime schema validation.
- **HTTP Client:** HTTPX for async external API integrations.
- **Security:** `pydantic-settings`, Fernet token encryption at rest, secure password hashing, and CORS middleware.

---

## 3. Four Core Integrations Analysis

### 1. Swiggy Instamart (Fast Commerce)
- **Official MCP Endpoint:** `https://mcp.swiggy.com/im`
- **Documentation:** `https://mcp.swiggy.com/builders/docs/`
- **Protocol:** Streamable HTTP / SSE transport with OAuth 2.0 token authentication.
- **Supported Capabilities:** Product catalog search, product detail inspection, store availability, cart item operations (add/update/remove), cart retrieval, checkout draft, order status tracking.
- **Safety Rule:** Every checkout requires a pending action with explicit elder/caregiver confirmation. Availability and prices must be revalidated before final confirmation.

### 2. Uber (Ride Booking)
- **Official Documentation:** `https://developer.uber.com/docs/third-party-rides-demand-mcp/introduction`
- **Architecture:** Uber API adapter.
- **Supported Capabilities:** Pickup and destination coordinate resolution, ride product estimates (Uber Go, Uber Auto, Premier), upfront fare ranges, and ETAs.
- **Safety & Boundary Rule:** Real ride booking requires verified production ride-demand API access. For unverified accounts, the adapter returns authentic estimates and prepares a handoff/deep-link or marked preview without faking a successful ride dispatch.

### 3. Namma Yatri (Open Mobility / Auto Rickshaw)
- **Architecture:** Adapter interface (`NammaYatriAdapter`).
- **Supported Capabilities:** Open mobility estimate schema, pickup/drop addresses, estimated fare ranges for Autos.
- **Boundary Rule:** When official partner API credentials are not active or public, provide an authorized intent handoff / deep-link structure. Never fabricate driver identities or fake booking responses.

### 4. Android Device Actions Bridge
- **Architecture:** Device action payload generated by the backend and dispatched to React Native.
- **Payload Schema:**
  ```json
  {
    "action_id": "act_call_001",
    "type": "open_dialer",
    "requires_confirmation": true,
    "payload": {
      "phone_number": "+919871234560",
      "display_name": "Ananya Sharma"
    }
  }
  ```
- **Execution:** React Native confirms with the elder via large buttons and spoken TTS, executes `Linking.openURL('tel:...')` or Android `ACTION_DIAL`, and sends the execution result back to `POST /api/v1/device-actions/result`.
- **Compliance:** Respects Android permissions; does not attempt direct unauthorized OS calls from FastAPI.

---

## 4. API Endpoints Contract Overview

The backend will expose clean, consistent `/api/v1` routes:
- `POST /api/v1/chat/message`: Main conversational entrypoint.
- `POST /api/v1/actions/confirm`: Consequential action confirmation with idempotency key.
- `GET /api/v1/actions/pending`: List pending actions requiring confirmation.
- `GET /api/v1/integrations`: List available integration statuses.
- `GET /api/v1/integrations/{provider}/status`: Individual provider connection state.
- `POST /api/v1/integrations/{provider}/connect`: OAuth connection initiation.
- `GET /api/v1/conversations/{conversation_id}`: Message history retrieval.
- `GET /api/v1/activity`: Activity audit trail.
- `POST /api/v1/device-actions/result`: Android device action execution report.
- `GET /health`: Health check and system readiness probe.

---

## 5. Audit Conclusion
The existing frontend is well-structured and ready for seamless backend hookup. The backend architecture strictly enforces directory isolation, safety controls, explicit tool allowlisting, and robust fallback handling.
