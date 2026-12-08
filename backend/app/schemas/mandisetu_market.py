from pydantic import BaseModel, Field


class NetRealizationRequest(BaseModel):
    modal_price_per_qtl: float = Field(..., gt=0)
    quantity_qtl: float = Field(..., gt=0, le=10000)
    distance_km: float = Field(default=0.0, ge=0, le=3000)
    cost_per_km_per_qtl: float = Field(default=0.45, ge=0, le=50)
    base_loading_cost: float = Field(default=0.0, ge=0, le=50000)
    custom_transport_cost: float | None = Field(default=None, ge=0)
    handling_cost_per_qtl: float = Field(default=25.0, ge=0, le=500)
    mandi_fee_pct: float = Field(default=1.0, ge=0, le=10)
    commission_pct: float = Field(default=0.0, ge=0, le=10)
    other_expenses: float = Field(default=0.0, ge=0, le=100000)


class NetRealizationResult(BaseModel):
    modal_price_per_qtl: float
    quantity_qtl: float
    gross_value: float
    transport_cost: float
    handling_cost: float
    market_charges: float
    other_expenses: float
    total_expenses: float
    net_realization: float
    net_per_quintal: float
    cost_per_quintal: float
    transport_source: str
    disclaimer: str


class MarketCompareRequest(BaseModel):
    client_id: str = Field(default="guest", max_length=64)
    state: str = Field(default="Bihar", max_length=64)
    origin_district: str = Field(default="Patna", max_length=80)
    commodity: str = Field(..., min_length=1, max_length=80)
    grade: str = Field(default="All", max_length=40)
    quantity_qtl: float = Field(..., gt=0, le=10000)
    include_sample: bool = False
    custom_transport_per_qtl: float | None = Field(default=None, ge=0)
    custom_handling_per_qtl: float | None = Field(default=None, ge=0)
    other_expenses: float = Field(default=0.0, ge=0)


class MarketOptionResult(BaseModel):
    rank: int
    option_type: str  # "mandi" | "verified_buyer"
    market_name: str
    district: str
    commodity: str
    grade: str
    unit: str
    price_date: str
    source: str
    is_sample: bool
    is_verified_buyer: bool = False
    calculation: NetRealizationResult
    delta_vs_best: float = 0.0


class MarketComparisonResponse(BaseModel):
    comparison_id: int | None = None
    commodity: str
    grade: str
    quantity_qtl: float
    origin_district: str
    available: bool
    contains_sample_data: bool
    ranked_options: list[MarketOptionResult] = []
    best_option: MarketOptionResult | None = None
    highest_headline_option: MarketOptionResult | None = None
    headline_vs_net_note: str | None = None
    notice: str | None = None


class AiMarketAdviceRequest(BaseModel):
    comparison_id: int | None = None
    client_id: str = Field(default="guest", max_length=64)
    commodity: str = Field(default="Paddy", max_length=80)
    grade: str = Field(default="All", max_length=40)
    quantity_qtl: float = Field(default=10.0, gt=0)
    origin_district: str = Field(default="Patna", max_length=80)
    language: str = Field(default="en", max_length=16)
    ranked_options: list[MarketOptionResult] = []


class AiMarketAdviceResponse(BaseModel):
    advice: str
    provider: str
    is_fallback: bool
    sources: list[str] = []
    disclaimer: str
