from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class NammaYatriEstimate(BaseModel):
    vehicle_type: str = "Auto Rickshaw"
    fare_min: float
    fare_max: float
    formatted_fare: str
    currency: str = "INR"
    distance_km: float
    eta_minutes: int
    tariff_model: str = "Municipal Meter + Tech Fee"


class NammaYatriHandoff(BaseModel):
    request_id: str
    status: str = "handoff_only"
    pickup_address: str
    destination_address: str
    estimate: NammaYatriEstimate
    deep_link_url: str
    web_app_url: str
    is_authorized_partner: bool = False
    access_limitation_doc: str = (
        "Namma Yatri uses the open Beckn Protocol (ONDC / Mobility BAP/BPP). "
        "Direct server-to-server dispatch requires formal Beckn BAP network registry authorization. "
        "Verified municipal tariff estimates and mobile intent deep links are provided."
    )
