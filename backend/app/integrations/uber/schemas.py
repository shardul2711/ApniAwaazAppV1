from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class UberProductEstimate(BaseModel):
    product_id: str
    display_name: str  # Uber Auto, Uber Go, Uber Premier
    fare_min: float
    fare_max: float
    formatted_fare: str
    currency: str = "INR"
    eta_minutes: int
    capacity: int


class UberRideEstimateResponse(BaseModel):
    pickup_address: str
    destination_address: str
    distance_km: float
    duration_minutes: int
    estimates: List[UberProductEstimate]


class UberBookingHandoff(BaseModel):
    booking_id: str
    status: str  # estimate_only, handoff_ready, awaiting_confirmation
    pickup_address: str
    destination_address: str
    selected_product: UberProductEstimate
    deep_link_url: str
    is_live_dispatch_supported: bool = False
    limitation_note: str = "Live automatic ride dispatch requires active Uber Third-Party Demand production partner keys. Handoff deep link is prepared."
