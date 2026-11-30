from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class InstamartProduct(BaseModel):
    id: str
    name: str
    hindi_name: Optional[str] = None
    marathi_name: Optional[str] = None
    price: float
    unit: str
    category: str
    in_stock: bool
    store_name: str = "Swiggy Instamart"


class InstamartCartItem(BaseModel):
    product_id: str
    name: str
    quantity: int
    price: float


class InstamartCart(BaseModel):
    items: List[InstamartCartItem]
    subtotal: float
    delivery_fee: float = 25.0
    total: float
    delivery_address: str


class InstamartOrderDraft(BaseModel):
    draft_id: str
    items: List[InstamartCartItem]
    total_amount: float
    delivery_address: str
    estimated_delivery_minutes: int = 15
    status: str = "awaiting_confirmation"


class InstamartOrderStatus(BaseModel):
    order_id: str
    status: str  # confirmed, packing, dispatched, delivered, cancelled
    items: List[InstamartCartItem]
    total: float
    estimated_delivery_minutes: int
    partner: str = "Swiggy Instamart"
