from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class IntegrationStatus(BaseModel):
    provider: str
    name: str
    category: str  # grocery, ride, device
    status: str  # connected, disconnected, expired, unconfigured
    is_mcp: bool
    description: str
    capabilities: List[str]


class IntegrationConnectRequest(BaseModel):
    auth_code: Optional[str] = None
    redirect_uri: Optional[str] = None
