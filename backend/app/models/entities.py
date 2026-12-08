from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(24), default="farmer", index=True)
    phone: Mapped[str] = mapped_column(String(20), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    profile: Mapped["FarmerProfile | None"] = relationship(back_populates="user", uselist=False)
    buyer_profile: Mapped["BuyerProfile | None"] = relationship(
        back_populates="user", foreign_keys="BuyerProfile.user_id", uselist=False
    )


class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(120), default="Kisan")
    preferred_language: Mapped[str] = mapped_column(String(16), default="hi")
    village: Mapped[str] = mapped_column(String(120), default="")
    district: Mapped[str] = mapped_column(String(80), default="Patna")
    state: Mapped[str] = mapped_column(String(64), default="Bihar", index=True)
    primary_crop: Mapped[str] = mapped_column(String(80), default="Paddy")
    crops_grown: Mapped[str] = mapped_column(String(255), default="Paddy, Wheat")
    consent_given: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User | None"] = relationship(back_populates="profile")
    farms: Mapped[list["Farm"]] = relationship(back_populates="profile", cascade="all, delete-orphan")


class Farm(Base):
    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("farmer_profiles.id"), index=True)
    district: Mapped[str] = mapped_column(String(80), default="Patna")
    village: Mapped[str] = mapped_column(String(120), default="")
    land_area_acres: Mapped[float] = mapped_column(Float, default=2.0)
    soil_type: Mapped[str] = mapped_column(String(80), default="Young Alluvium (Khadar)")
    irrigation_available: Mapped[str] = mapped_column(String(80), default="Tubewell")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    profile: Mapped["FarmerProfile"] = relationship(back_populates="farms")
    crops: Mapped[list["Crop"]] = relationship(back_populates="farm", cascade="all, delete-orphan")


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), index=True)
    crop_name: Mapped[str] = mapped_column(String(80))
    variety: Mapped[str] = mapped_column(String(120), default="")
    sowing_date: Mapped[str] = mapped_column(String(32), default="")
    growth_stage: Mapped[str] = mapped_column(String(80), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    farm: Mapped["Farm"] = relationship(back_populates="crops")


class FarmingSession(Base):
    __tablename__ = "farming_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    season: Mapped[str] = mapped_column(String(32))
    concern: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    title: Mapped[str] = mapped_column(String(160), default="Farming Chat")
    language: Mapped[str] = mapped_column(String(16), default="hi")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), index=True)
    role: Mapped[str] = mapped_column(String(16))  # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(16), default="hi")
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=True)
    tools_used: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class CropDiagnosis(Base):
    __tablename__ = "crop_diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    crop: Mapped[str] = mapped_column(String(80))
    growth_stage: Mapped[str] = mapped_column(String(80), default="")
    symptoms: Mapped[str] = mapped_column(Text, default="")
    filename: Mapped[str] = mapped_column(String(255))
    possible_problem: Mapped[str] = mapped_column(String(200))
    uncertainty_note: Mapped[str] = mapped_column(Text, default="")
    expert_needed: Mapped[bool] = mapped_column(Boolean, default=True)
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    district: Mapped[str] = mapped_column(String(80), default="Patna")
    crop: Mapped[str] = mapped_column(String(80), default="Paddy")
    season: Mapped[str] = mapped_column(String(32), default="Kharif")
    category: Mapped[str] = mapped_column(String(60), default="General")
    title: Mapped[str] = mapped_column(String(200))
    what_to_do: Mapped[str] = mapped_column(Text)
    why_it_matters: Mapped[str] = mapped_column(Text, default="")
    when_to_do: Mapped[str] = mapped_column(String(160), default="")
    precautions: Mapped[str] = mapped_column(Text, default="")
    data_source: Mapped[str] = mapped_column(String(160), default="Bihar Agronomic Guide")
    confidence_note: Mapped[str] = mapped_column(String(160), default="Medium")
    is_saved: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SavedArticle(Base):
    __tablename__ = "saved_articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    article_id: Mapped[str] = mapped_column(String(80), index=True)
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CachedMarketRecord(Base):
    __tablename__ = "cached_market_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    market_id: Mapped[int | None] = mapped_column(ForeignKey("markets.id"), nullable=True, index=True)
    state: Mapped[str] = mapped_column(String(64), default="Bihar", index=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    market_name: Mapped[str] = mapped_column(String(120))
    commodity: Mapped[str] = mapped_column(String(80), index=True)
    variety: Mapped[str] = mapped_column(String(80), default="")
    grade: Mapped[str] = mapped_column(String(40), default="FAQ", index=True)
    min_price: Mapped[int] = mapped_column(Integer)
    max_price: Mapped[int] = mapped_column(Integer)
    modal_price: Mapped[int] = mapped_column(Integer)
    unit: Mapped[str] = mapped_column(String(32), default="Rs/Quintal")
    price_date: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(120))
    is_sample: Mapped[bool] = mapped_column(Boolean, default=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class RateLimitRecord(Base):
    __tablename__ = "rate_limit_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ip: Mapped[str] = mapped_column(String(64), index=True)
    requested_at: Mapped[float] = mapped_column(Float, index=True)


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    revoked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    language: Mapped[str] = mapped_column(String(16), default="hi")
    offline_sync_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    voice_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# --- MANDISETU P0 Entities ---


class Market(Base):
    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    state: Mapped[str] = mapped_column(String(64), default="Bihar", index=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    market_type: Mapped[str] = mapped_column(String(32), default="APMC")
    mandi_fee_pct: Mapped[float] = mapped_column(Float, default=1.0)
    handling_charge_per_qtl: Mapped[float] = mapped_column(Float, default=25.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class TransportCostRule(Base):
    __tablename__ = "transport_cost_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    origin_district: Mapped[str] = mapped_column(String(80), index=True)
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id"), index=True)
    distance_km: Mapped[float] = mapped_column(Float, default=20.0)
    cost_per_km_per_qtl: Mapped[float] = mapped_column(Float, default=0.45)
    base_loading_cost: Mapped[float] = mapped_column(Float, default=200.0)


class MarketComparison(Base):
    __tablename__ = "market_comparisons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    commodity: Mapped[str] = mapped_column(String(80))
    grade: Mapped[str] = mapped_column(String(40), default="FAQ")
    quantity_qtl: Mapped[float] = mapped_column(Float)
    origin_district: Mapped[str] = mapped_column(String(80))
    inputs_json: Mapped[str] = mapped_column(Text, default="{}")
    results_json: Mapped[str] = mapped_column(Text, default="[]")
    best_option_label: Mapped[str] = mapped_column(String(120), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AiMarketInsight(Base):
    __tablename__ = "ai_market_insights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    comparison_id: Mapped[int | None] = mapped_column(ForeignKey("market_comparisons.id"), nullable=True, index=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    commodity: Mapped[str] = mapped_column(String(80))
    district: Mapped[str] = mapped_column(String(80))
    language: Mapped[str] = mapped_column(String(16), default="en")
    insight_text: Mapped[str] = mapped_column(Text)
    provider: Mapped[str] = mapped_column(String(64), default="fallback")
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=True)
    disclaimer: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ProduceListing(Base):
    __tablename__ = "produce_listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farmer_profile_id: Mapped[int] = mapped_column(ForeignKey("farmer_profiles.id"), index=True)
    commodity: Mapped[str] = mapped_column(String(80), index=True)
    variety: Mapped[str] = mapped_column(String(80), default="")
    grade: Mapped[str] = mapped_column(String(40), default="FAQ")
    quantity_qtl: Mapped[float] = mapped_column(Float)
    expected_price_per_qtl: Mapped[float | None] = mapped_column(Float, nullable=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    status: Mapped[str] = mapped_column(String(24), default="available", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class BuyerProfile(Base):
    __tablename__ = "buyer_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    business_name: Mapped[str] = mapped_column(String(160))
    buyer_type: Mapped[str] = mapped_column(String(40), default="Wholesaler")
    license_or_gst: Mapped[str] = mapped_column(String(80), default="")
    state: Mapped[str] = mapped_column(String(64), default="Bihar")
    district: Mapped[str] = mapped_column(String(80), index=True)
    verification_status: Mapped[str] = mapped_column(String(24), default="pending", index=True)
    verification_notes: Mapped[str] = mapped_column(Text, default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    verified_by_admin_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="buyer_profile", foreign_keys=[user_id])


class BuyerDemand(Base):
    __tablename__ = "buyer_demands"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyer_profiles.id"), index=True)
    commodity: Mapped[str] = mapped_column(String(80), index=True)
    grade: Mapped[str] = mapped_column(String(40), default="FAQ")
    required_quantity_qtl: Mapped[float] = mapped_column(Float)
    offered_price_per_qtl: Mapped[float] = mapped_column(Float)
    delivery_location: Mapped[str] = mapped_column(String(120))
    valid_until: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(24), default="open", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SellingRequest(Base):
    __tablename__ = "selling_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    seller_type: Mapped[str] = mapped_column(String(16), default="farmer")
    farmer_profile_id: Mapped[int | None] = mapped_column(ForeignKey("farmer_profiles.id"), nullable=True, index=True)
    produce_listing_id: Mapped[int | None] = mapped_column(ForeignKey("produce_listings.id"), nullable=True)
    target_buyer_id: Mapped[int | None] = mapped_column(ForeignKey("buyer_profiles.id"), nullable=True)
    commodity: Mapped[str] = mapped_column(String(80), index=True)
    grade: Mapped[str] = mapped_column(String(40), default="FAQ")
    quantity_qtl: Mapped[float] = mapped_column(Float)
    asking_price_per_qtl: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="open", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class BuyerOffer(Base):
    __tablename__ = "buyer_offers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    selling_request_id: Mapped[int] = mapped_column(ForeignKey("selling_requests.id"), index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyer_profiles.id"), index=True)
    offered_price_per_qtl: Mapped[float] = mapped_column(Float)
    quantity_qtl: Mapped[float] = mapped_column(Float)
    transport_borne_by: Mapped[str] = mapped_column(String(16), default="buyer")
    notes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(24), default="pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SellingOrder(Base):
    __tablename__ = "selling_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    selling_request_id: Mapped[int] = mapped_column(ForeignKey("selling_requests.id"), unique=True)
    accepted_offer_id: Mapped[int] = mapped_column(ForeignKey("buyer_offers.id"), unique=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyer_profiles.id"), index=True)
    seller_type: Mapped[str] = mapped_column(String(16), default="farmer")
    farmer_profile_id: Mapped[int | None] = mapped_column(ForeignKey("farmer_profiles.id"), nullable=True, index=True)
    agreed_price_per_qtl: Mapped[float] = mapped_column(Float)
    quantity_qtl: Mapped[float] = mapped_column(Float)
    gross_amount: Mapped[float] = mapped_column(Float)
    deductions_amount: Mapped[float] = mapped_column(Float, default=0.0)
    net_payable: Mapped[float] = mapped_column(Float)
    order_status: Mapped[str] = mapped_column(String(24), default="confirmed", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DeliveryTracking(Base):
    __tablename__ = "delivery_tracking"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("selling_orders.id"), index=True)
    status: Mapped[str] = mapped_column(String(24))
    vehicle_no: Mapped[str] = mapped_column(String(32), default="")
    remarks: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("selling_orders.id"), index=True)
    payer_buyer_id: Mapped[int] = mapped_column(ForeignKey("buyer_profiles.id"))
    amount: Mapped[float] = mapped_column(Float)
    payment_method: Mapped[str] = mapped_column(String(32), default="Bank Transfer")
    payment_status: Mapped[str] = mapped_column(String(24), default="pending", index=True)
    reference_no: Mapped[str] = mapped_column(String(80), default="")
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
