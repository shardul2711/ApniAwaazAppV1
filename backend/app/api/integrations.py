from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database.session import get_db
from app.database.repositories import UserRepository, IntegrationRepository
from app.schemas.common import ApiResponse
from app.schemas.integrations import IntegrationStatus, IntegrationConnectRequest
from app.core.config import settings

router = APIRouter(prefix="/api/v1/integrations", tags=["Integrations"])

@router.get("", response_model=ApiResponse[List[IntegrationStatus]])
async def list_integrations(db: AsyncSession = Depends(get_db)):
    user = await UserRepository.get_or_create_default_user(db)
    
    # Check Instamart
    instamart_conn = await IntegrationRepository.get_connection(db, user.id, "instamart")
    instamart_status = instamart_conn.status if instamart_conn else ("connected" if settings.SWIGGY_MCP_URL else "unconfigured")
    
    # Check Uber
    uber_conn = await IntegrationRepository.get_connection(db, user.id, "uber")
    uber_status = uber_conn.status if uber_conn else ("connected" if settings.UBER_CLIENT_ID else "unconfigured")
    
    # Check Namma Yatri
    namma_status = "connected" if settings.NAMMA_YATRI_BASE_URL else "unconfigured"

    items: List[IntegrationStatus] = [
        IntegrationStatus(
            provider="instamart",
            name="Swiggy Instamart",
            category="grocery",
            status=instamart_status,
            is_mcp=True,
            description="Official Swiggy Instamart MCP for instant grocery catalog search and confirmed order draft.",
            capabilities=["catalog_search", "availability_check", "cart_management", "order_tracking"],
        ),
        IntegrationStatus(
            provider="uber",
            name="Uber",
            category="ride",
            status=uber_status,
            is_mcp=False,
            description="Uber Third-Party Rides Demand API adapter for ride fare estimates and booking previews.",
            capabilities=["fare_estimate", "pickup_eta", "booking_handoff"],
        ),
        IntegrationStatus(
            provider="namma_yatri",
            name="Namma Yatri",
            category="ride",
            status=namma_status,
            is_mcp=False,
            description="Namma Yatri open mobility adapter and transparent driver handoff for Auto Rickshaws.",
            capabilities=["auto_estimate", "open_mobility_handoff"],
        ),
        IntegrationStatus(
            provider="android_device",
            name="Android Device Actions",
            category="device",
            status="connected",
            is_mcp=False,
            description="Native Android phone dialer (ACTION_DIAL), contacts lookup, and application activity history.",
            capabilities=["open_dialer", "contact_lookup", "activity_history"],
        ),
    ]
    return ApiResponse(
        status="success",
        message="Available integrations listed.",
        data=items,
    )

@router.get("/{provider}/status", response_model=ApiResponse[IntegrationStatus])
async def get_provider_status(provider: str, db: AsyncSession = Depends(get_db)):
    all_res = await list_integrations(db)
    for item in all_res.data:
        if item.provider == provider:
            return ApiResponse(status="success", message=f"{item.name} status retrieved.", data=item)
    raise HTTPException(status_code=404, detail=f"Integration provider '{provider}' not found.")

@router.post("/{provider}/connect", response_model=ApiResponse[dict])
async def connect_provider(provider: str, req: IntegrationConnectRequest, db: AsyncSession = Depends(get_db)):
    user = await UserRepository.get_or_create_default_user(db)
    if provider == "instamart":
        # Save connection record or return auth URL
        await IntegrationRepository.save_connection(
            db, user_id=user.id, provider="instamart", access_token=req.auth_code or "mock_instamart_token", status="connected"
        )
        return ApiResponse(
            status="success",
            message="Swiggy Instamart connected successfully.",
            data={"provider": "instamart", "connected": True},
        )
    elif provider == "uber":
        await IntegrationRepository.save_connection(
            db, user_id=user.id, provider="uber", access_token=req.auth_code or "mock_uber_token", status="connected"
        )
        return ApiResponse(
            status="success",
            message="Uber connected successfully.",
            data={"provider": "uber", "connected": True},
        )
    raise HTTPException(status_code=400, detail=f"Provider '{provider}' does not support dynamic connect.")
