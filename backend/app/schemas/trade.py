from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class ProduceCreate(BaseModel):
    commodity: str = Field(..., min_length=1, max_length=80)
    variety: str = Field(default="", max_length=80)
    grade: str = Field(default="FAQ", max_length=40)
    quantity_qtl: float = Field(..., gt=0, le=10000)
    expected_price_per_qtl: float | None = Field(default=None, gt=0)
    district: str = Field(default="Patna", max_length=80)


class ProduceItem(BaseModel):
    id: int
    farmer_profile_id: int
    commodity: str
    variety: str
    grade: str
    quantity_qtl: float
    expected_price_per_qtl: float | None
    district: str
    status: str
    created_at: datetime


class BuyerProfileUpsert(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=160)
    buyer_type: Literal["Wholesaler", "Processor", "Exporter", "Retailer"] = "Wholesaler"
    license_or_gst: str = Field(..., min_length=3, max_length=80)
    state: str = Field(default="Bihar", max_length=64)
    district: str = Field(default="Patna", max_length=80)
    is_demo: bool = False


class BuyerProfileItem(BaseModel):
    id: int
    user_id: int
    business_name: str
    buyer_type: str
    license_or_gst: str
    state: str
    district: str
    verification_status: str
    verification_notes: str
    is_demo: bool
    created_at: datetime


class BuyerDemandCreate(BaseModel):
    commodity: str = Field(..., min_length=1, max_length=80)
    grade: str = Field(default="FAQ", max_length=40)
    required_quantity_qtl: float = Field(..., gt=0, le=50000)
    offered_price_per_qtl: float = Field(..., gt=0)
    delivery_location: str = Field(..., min_length=2, max_length=120)
    valid_until: str = Field(default="", max_length=32)


class BuyerDemandItem(BaseModel):
    id: int
    buyer_id: int
    business_name: str
    buyer_type: str
    verification_status: str
    is_demo: bool
    commodity: str
    grade: str
    required_quantity_qtl: float
    offered_price_per_qtl: float
    delivery_location: str
    valid_until: str
    status: str
    created_at: datetime


class SellingRequestCreate(BaseModel):
    produce_listing_id: int | None = None
    target_buyer_id: int | None = None
    commodity: str = Field(..., min_length=1, max_length=80)
    grade: str = Field(default="FAQ", max_length=40)
    quantity_qtl: float = Field(..., gt=0, le=10000)
    asking_price_per_qtl: float | None = Field(default=None, gt=0)


class SellingRequestItem(BaseModel):
    id: int
    seller_type: str
    farmer_profile_id: int | None
    produce_listing_id: int | None
    target_buyer_id: int | None
    commodity: str
    grade: str
    quantity_qtl: float
    asking_price_per_qtl: float | None
    status: str
    created_at: datetime


class BuyerOfferCreate(BaseModel):
    offered_price_per_qtl: float = Field(..., gt=0)
    quantity_qtl: float = Field(..., gt=0, le=10000)
    transport_borne_by: Literal["buyer", "seller"] = "buyer"
    notes: str = Field(default="", max_length=500)


class BuyerOfferItem(BaseModel):
    id: int
    selling_request_id: int
    buyer_id: int
    buyer_name: str
    buyer_verification_status: str
    offered_price_per_qtl: float
    quantity_qtl: float
    transport_borne_by: str
    notes: str
    status: str
    created_at: datetime


class DeliveryUpdate(BaseModel):
    status: Literal["dispatched", "in_transit", "delivered", "completed"]
    vehicle_no: str = Field(default="", max_length=32)
    remarks: str = Field(default="", max_length=300)


class PaymentUpdate(BaseModel):
    payment_status: Literal["pending", "escrow", "paid", "failed"]
    payment_method: str = Field(default="Bank Transfer", max_length=32)
    reference_no: str = Field(default="", max_length=80)


class BuyerVerifyUpdate(BaseModel):
    status: Literal["verified", "rejected"]
    notes: str = Field(default="", max_length=300)
