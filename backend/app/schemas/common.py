from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    status: str = Field(default="success", description="Status code: success, error, awaiting_confirmation, succeeded")
    message: str = Field(description="User-facing descriptive message")
    data: Optional[T] = Field(default=None, description="Response payload")
    error: Optional[str] = Field(default=None, description="Error message if any")

class HealthStatus(BaseModel):
    status: str
    app: str
    version: str
    environment: str
    database: str
