from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class ActionDetails(BaseModel):
    pickup: Optional[str] = None
    destination: Optional[str] = None
    fare_estimate: Optional[str] = None
    vehicle_type: Optional[str] = None
    items: Optional[List[Dict[str, Any]]] = None
    total_amount: Optional[float] = None
    contact_name: Optional[str] = None
    phone_number: Optional[str] = None


class PendingActionResponse(BaseModel):
    action_id: str
    type: str  # grocery_checkout, book_ride, open_dialer, contact_lookup
    summary: str
    spoken_summary: Optional[str] = None
    requires_confirmation: bool = True
    payload: Dict[str, Any]
    status: str
    expires_at: datetime


class ActionConfirmRequest(BaseModel):
    action_id: str
    confirmed: bool
    idempotency_key: Optional[str] = None


class ActionConfirmResponse(BaseModel):
    action_id: str
    status: str  # succeeded, cancelled, failed
    summary: str
    result: Optional[Dict[str, Any]] = None


class DeviceActionResultRequest(BaseModel):
    action_id: str
    device_action_type: str  # open_dialer, contact_lookup
    success: bool
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
