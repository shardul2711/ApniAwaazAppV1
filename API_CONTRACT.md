# API Contract: Apni Awaaz Backend & Service Boundaries

**Version:** 2.0.0  
**Target Backend:** Python FastAPI + LangGraph Orchestrator + MCP  
**Configurable Base URL:**  
- Android Emulator: `http://10.0.2.2:8000`  
- Physical Android / iOS Device: `http://<YOUR_LAN_IP>:8000` (e.g. `http://192.168.1.15:8000`)  
- iOS Simulator / Web: `http://localhost:8000`  
- Environment Variable: `EXPO_PUBLIC_API_BASE_URL`  

---

## 1. Overview & Service Boundaries

Apni Awaaz features a modular client-server architecture:
- **Frontend:** React Native Expo (Android-first) with Wispr Flow (`com.wispr.flowapp`) system-overlay voice dictation.
- **Backend:** Python FastAPI located in `ApniAwaazApp/backend/` powered by a central LangGraph state machine and official Python MCP SDK.
- **Safety Gate:** Consequential operations (ordering groceries, booking rides, initiating calls) strictly mandate explicit elder confirmation before execution.

---

## 2. Production REST API Endpoints Specification

### A. Health & Readiness
- **GET `/health`**
  - **Response:**
    ```json
    {
      "status": "success",
      "message": "Apni Awaaz Backend is healthy and running.",
      "data": {
        "status": "healthy",
        "app": "Apni Awaaz Backend",
        "version": "1.0.0",
        "environment": "development",
        "database": "connected"
      }
    }
    ```
- **GET `/ready`**
  - Database connectivity probe.

---

### B. Conversational Voice & Chat (`/api/v1/chat`)
- **POST `/api/v1/chat/message`**
  - Receives final Wispr Flow dictation or typed text in Marathi, Hindi, or English.
  - **Request:**
    ```json
    {
      "conversation_id": "conv-uuid-optional",
      "message": "हॉस्पिटलसाठी रिक्षा बुक करा",
      "language": "mr",
      "user_context": {
        "current_screen": "home",
        "elder_name": "मीरा"
      }
    }
    ```
  - **Response:**
    ```json
    {
      "status": "success",
      "message": "Message processed successfully.",
      "data": {
        "conversation_id": "conv-uuid-12345",
        "message": "मी Max Super Speciality Hospital साठी रिक्षाचे तपशील तयार केले आहेत...",
        "spoken_response": "मी Max Super Speciality Hospital साठी रिक्षाचे तपशील तयार केले आहेत. अंदाजे भाडे ₹85 - ₹95 आहे. नक्की बुक करू का?",
        "language": "mr",
        "detected_intent": "ride_booking",
        "action": {
          "action_id": "act_ride_abc123",
          "type": "book_ride",
          "summary": "Auto to Max Super Speciality Hospital",
          "spoken_summary": "...",
          "requires_confirmation": true,
          "payload": {
            "pickup": "Home (B-42 Green Park)",
            "destination": "Max Super Speciality Hospital",
            "vehicle_type": "Auto Rickshaw",
            "fare_estimate": "₹85 - ₹95",
            "provider": "uber"
          },
          "status": "awaiting_confirmation",
          "expires_at": "2026-11-30T18:30:00Z"
        },
        "data": null
      }
    }
    ```

---

### C. Consequential Action Confirmation (`/api/v1/actions`)
- **POST `/api/v1/actions/confirm`**
  - Confirms or cancels a pending action with session ownership, expiration, and idempotency checks.
  - **Request:**
    ```json
    {
      "action_id": "act_ride_abc123",
      "confirmed": true,
      "idempotency_key": "idem-uuid-999"
    }
    ```
  - **Response:**
    ```json
    {
      "status": "success",
      "message": "Action processed successfully.",
      "data": {
        "action_id": "act_ride_abc123",
        "status": "succeeded",
        "summary": "Auto to Max Super Speciality Hospital",
        "result": {
          "booking_id": "bk_auto_abc123",
          "vehicle_type": "Auto Rickshaw",
          "driver_name": "Ramesh Kumar",
          "vehicle_number": "DL 1RN 4482",
          "driver_phone": "+91 98765 43210",
          "eta_minutes": 4,
          "status": "arriving"
        }
      }
    }
    ```
- **GET `/api/v1/actions/pending`**
  - Returns active pending actions awaiting user confirmation.

---

### D. Android Device Actions Bridge (`/api/v1/device-actions`)
- **POST `/api/v1/device-actions/result`**
  - React Native reports native execution outcome (e.g. `ACTION_DIAL`).
  - **Request:**
    ```json
    {
      "action_id": "act_call_001",
      "device_action_type": "ACTION_DIAL",
      "success": true,
      "result_data": { "launched": true },
      "error_message": null
    }
    ```
  - **Response:**
    ```json
    {
      "status": "success",
      "message": "Device action outcome recorded.",
      "data": {
        "action_id": "act_call_001",
        "status": "succeeded",
        "recorded": true
      }
    }
    ```

---

### E. Integrations (`/api/v1/integrations`)
- **GET `/api/v1/integrations`**
  - Lists verified integration providers:
    1. `instamart` (Swiggy Instamart Official MCP)
    2. `uber` (Uber Rides Demand API Adapter)
    3. `namma_yatri` (Namma Yatri Open Mobility Adapter)
    4. `android_device` (Native Android Phone Dialer & Contacts Bridge)
- **GET `/api/v1/integrations/{provider}/status`**
- **POST `/api/v1/integrations/{provider}/connect`**

---

### F. User Activity Audit Trail (`/api/v1/activity`)
- **GET `/api/v1/activity`**
  - Returns chronological activity history log.
