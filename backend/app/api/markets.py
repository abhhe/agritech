from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.mandisetu_market import (
    AiMarketAdviceRequest,
    AiMarketAdviceResponse,
    MarketCompareRequest,
    MarketComparisonResponse,
    NetRealizationRequest,
    NetRealizationResult,
)
from app.schemas.market_schemes_knowledge import MarketPricesResponse
from app.services.ai_service import generate_assistant_reply
from app.services.market_advisor_service import generate_market_advice
from app.services.market_service import fetch_market_prices
from app.services.net_realization_service import (
    calculate_net_realization,
    compare_selling_options,
)
from app.services.weather_service import BIHAR_DISTRICTS

router = APIRouter(prefix="/markets", tags=["markets"])


class MarketSellingGuidanceRequest(BaseModel):
    district: str = Field(default="Patna", max_length=80)
    crop: str = Field(default="Paddy", max_length=80)
    language: str = Field(default="en", max_length=16)


@router.get("")
def list_market_metadata():
    return {
        "states": ["Bihar"],
        "districts": list(BIHAR_DISTRICTS.keys()),
        "crops": ["Paddy", "Wheat", "Maize", "Potato", "Litchi", "Mustard"],
        "grades": ["All", "FAQ", "Grade A", "Grade B"],
    }


@router.get("/prices", response_model=MarketPricesResponse)
async def get_market_prices(
    state: str = "Bihar",
    district: str = "All",
    market: str = "All",
    crop: str = "All",
    grade: str = "All",
    include_sample: bool = False,
    db: Session = Depends(get_db),
):
    return await fetch_market_prices(
        db=db,
        state=state,
        district=district,
        market=market,
        crop=crop,
        grade=grade,
        include_sample=include_sample,
    )


@router.post("/net-realization", response_model=NetRealizationResult)
def compute_net_realization(payload: NetRealizationRequest):
    return calculate_net_realization(payload)


@router.post("/compare", response_model=MarketComparisonResponse)
async def compare_markets(payload: MarketCompareRequest, db: Session = Depends(get_db)):
    return await compare_selling_options(db=db, req=payload)


@router.post("/ai-advice", response_model=AiMarketAdviceResponse)
async def get_ai_market_advice(
    payload: AiMarketAdviceRequest, db: Session = Depends(get_db)
):
    return await generate_market_advice(db=db, req=payload)


@router.post("/selling-guidance")
async def get_market_selling_guidance(payload: MarketSellingGuidanceRequest):
    """Uses Gemini (when GEMINI_API_KEY is configured) or reference fallback for Bihar selling advice.
    Does NOT invent live mandi prices.
    """
    crop_name = "general crops" if payload.crop == "All" else payload.crop
    district_name = "Bihar" if payload.district == "All" else payload.district
    prompt = (
        f"Give practical selling, grading, storage, and PACS/FPO/local haat guidance for {crop_name} "
        f"in {district_name}, Bihar. Do NOT invent or guess today's mandi price numbers."
    )
    res = await generate_assistant_reply(
        message=prompt,
        language=payload.language,
        district=district_name,
        crop=crop_name,
        history=[],
    )
    return {
        "guidance": res.reply,
        "provider": res.provider,
        "is_fallback": res.is_fallback,
        "notice": res.notice,
    }
