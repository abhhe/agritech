"""Mandi Prices Service (AGMARKNET / data.gov.in integration + honest unavailable state).

Never presents sample data as live market prices.
- When MARKET_MODE=agmarknet and AGMARKNET_API_KEY is set, queries data.gov.in
  resource 9ef84268-d588-465a-a308-a864a43d0070 and caches rows in SQLite.
- When external data cannot be obtained, returns available=False with an honest
  limitation message. Sample data is ONLY returned if include_sample=True.
"""

from datetime import datetime, timedelta, timezone
import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import CachedMarketRecord
from app.schemas.market_schemes_knowledge import MarketPriceItem, MarketPricesResponse

AGMARKNET_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"

SAMPLE_DEMO_PRICES: list[MarketPriceItem] = [
    MarketPriceItem(
        state="Bihar",
        district="Rohtas",
        market_name="Sasaram Market (Demo Sample)",
        commodity="Paddy",
        commodity_hi="धान",
        variety="Common",
        grade="FAQ",
        min_price=2150,
        max_price=2320,
        modal_price=2240,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Patna",
        market_name="Patna City Mandi (Demo Sample)",
        commodity="Paddy",
        commodity_hi="धान",
        variety="Common",
        grade="FAQ",
        min_price=2080,
        max_price=2210,
        modal_price=2150,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Patna",
        market_name="Patna City Mandi (Demo Sample)",
        commodity="Wheat",
        commodity_hi="गेहूं",
        variety="Lokwan",
        grade="FAQ",
        min_price=2280,
        max_price=2480,
        modal_price=2380,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Purnia",
        market_name="Gulabbagh Market (Demo Sample)",
        commodity="Maize",
        commodity_hi="मक्का",
        variety="Yellow",
        grade="FAQ",
        min_price=1980,
        max_price=2210,
        modal_price=2100,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Muzaffarpur",
        market_name="Muzaffarpur Fruit Market (Demo Sample)",
        commodity="Litchi",
        commodity_hi="लीची",
        variety="Shahi",
        grade="Grade A",
        min_price=5500,
        max_price=7800,
        modal_price=6600,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Nalanda",
        market_name="Bihar Sharif Mandi (Demo Sample)",
        commodity="Potato",
        commodity_hi="आलू",
        variety="Jyoti",
        grade="Grade A",
        min_price=1250,
        max_price=1520,
        modal_price=1380,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Gaya",
        market_name="Gaya Grain Mandi (Demo Sample)",
        commodity="Wheat",
        commodity_hi="गेहूं",
        variety="HD-2967",
        grade="Grade A",
        min_price=2350,
        max_price=2560,
        modal_price=2450,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Bhagalpur",
        market_name="Bhagalpur Haat (Demo Sample)",
        commodity="Mustard",
        commodity_hi="सरसों",
        variety="Yellow",
        grade="FAQ",
        min_price=5100,
        max_price=5650,
        modal_price=5380,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
    MarketPriceItem(
        state="Bihar",
        district="Darbhanga",
        market_name="Darbhanga Mandi (Demo Sample)",
        commodity="Paddy",
        commodity_hi="धान",
        variety="Sona Masuri",
        grade="Grade A",
        min_price=2220,
        max_price=2450,
        modal_price=2340,
        unit="Rs/Quintal",
        price_date="Sample Reference",
        source="Sample Demonstration Data (Not Live)",
        is_sample=True,
    ),
]


def _filter_items(
    items: list[MarketPriceItem], state: str, district: str, market: str, crop: str, grade: str = "All"
) -> list[MarketPriceItem]:
    out = items
    if state and state.lower() != "all":
        out = [i for i in out if i.state.lower() == state.lower()]
    if district and district.lower() != "all":
        out = [i for i in out if i.district.lower() == district.lower()]
    if market and market.lower() != "all":
        out = [i for i in out if market.lower() in i.market_name.lower()]
    if crop and crop.lower() != "all":
        out = [i for i in out if i.commodity.lower() == crop.lower()]
    if grade and grade.lower() != "all":
        out = [i for i in out if i.grade.lower() == grade.lower()]
    return out


def prune_expired_market_records(db: Session, max_age_days: int = 7) -> int:
    """Safely prune cached market records older than max_age_days without interrupting API calls."""
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
        deleted = (
            db.query(CachedMarketRecord)
            .filter(CachedMarketRecord.fetched_at < cutoff)
            .delete(synchronize_session=False)
        )
        db.commit()
        return int(deleted or 0)
    except Exception:
        db.rollback()
        return 0


async def fetch_market_prices(
    db: Session,
    state: str = "Bihar",
    district: str = "All",
    market: str = "All",
    crop: str = "All",
    grade: str = "All",
    include_sample: bool = False,
) -> MarketPricesResponse:
    settings = get_settings()

    if settings.MARKET_MODE.lower() == "agmarknet" and settings.AGMARKNET_API_KEY.strip():
        try:
            params: dict[str, str | int] = {
                "api-key": settings.AGMARKNET_API_KEY.strip(),
                "format": "json",
                "limit": 30,
            }
            if state and state.lower() != "all":
                params["filters[state]"] = state
            if district and district.lower() != "all":
                params["filters[district]"] = district
            if crop and crop.lower() != "all":
                params["filters[commodity]"] = crop

            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"https://api.data.gov.in/resource/{AGMARKNET_RESOURCE_ID}",
                    params=params,
                )
                resp.raise_for_status()
                records = resp.json().get("records") or []

            items: list[MarketPriceItem] = []
            for r in records:
                item = MarketPriceItem(
                    state=str(r.get("state", state)),
                    district=str(r.get("district", "")),
                    market_name=str(r.get("market", "")),
                    commodity=str(r.get("commodity", "")),
                    commodity_hi=str(r.get("commodity", "")),
                    variety=str(r.get("variety", "") or ""),
                    grade=str(r.get("grade", "") or "Not Specified"),
                    min_price=int(float(r.get("min_price", 0) or 0)),
                    max_price=int(float(r.get("max_price", 0) or 0)),
                    modal_price=int(float(r.get("modal_price", 0) or 0)),
                    unit="Rs/Quintal",
                    price_date=str(r.get("arrival_date", "")),
                    source="AGMARKNET (data.gov.in)",
                    is_sample=False,
                )
                items.append(item)
                db.add(
                    CachedMarketRecord(
                        state=item.state,
                        district=item.district,
                        market_name=item.market_name,
                        commodity=item.commodity,
                        variety=item.variety,
                        grade=item.grade,
                        min_price=item.min_price,
                        max_price=item.max_price,
                        modal_price=item.modal_price,
                        unit=item.unit,
                        price_date=item.price_date,
                        source=item.source,
                        is_sample=False,
                    )
                )
            if items:
                db.commit()
                prune_expired_market_records(db, max_age_days=7)
            filtered = _filter_items(items, state, district, market, crop, grade)
            return MarketPricesResponse(
                available=True,
                is_sample=False,
                items=filtered,
                source="AGMARKNET (data.gov.in)",
            )
        except Exception as exc:
            # Tier 2: Check fresh non-sample DB cache (< 48 hours old)
            cutoff = datetime.now(timezone.utc) - timedelta(hours=48)
            cached_rows = (
                db.query(CachedMarketRecord)
                .filter(
                    CachedMarketRecord.is_sample.is_(False),
                    CachedMarketRecord.fetched_at >= cutoff,
                )
                .order_by(CachedMarketRecord.fetched_at.desc())
                .limit(50)
                .all()
            )
            if cached_rows:
                cached_items = [
                    MarketPriceItem(
                        state=r.state,
                        district=r.district,
                        market_name=r.market_name,
                        commodity=r.commodity,
                        commodity_hi=r.commodity,
                        variety=r.variety or "",
                        grade=r.grade or "Not Specified",
                        min_price=r.min_price,
                        max_price=r.max_price,
                        modal_price=r.modal_price,
                        unit=r.unit,
                        price_date=r.price_date,
                        source="AGMARKNET (Cached)",
                        is_sample=False,
                    )
                    for r in cached_rows
                ]
                filtered = _filter_items(cached_items, state, district, market, crop, grade)
                if filtered:
                    return MarketPricesResponse(
                        available=True,
                        is_sample=False,
                        items=filtered,
                        source="AGMARKNET (Cached)",
                    )
            return MarketPricesResponse(
                available=False,
                is_sample=False,
                items=[],
                source="AGMARKNET (data.gov.in)",
                error_message=f"Could not fetch live mandi prices ({type(exc).__name__}).",
            )

    if include_sample:
        filtered = _filter_items(SAMPLE_DEMO_PRICES, state, district, market, crop, grade)
        return MarketPricesResponse(
            available=True,
            is_sample=True,
            items=filtered,
            source="Sample Demonstration Data (Not Live)",
            error_message=None,
        )

    return MarketPricesResponse(
        available=False,
        is_sample=False,
        items=[],
        source="AGMARKNET (data.gov.in)",
        error_message=(
            "Live mandi prices require AGMARKNET_API_KEY (data.gov.in) and MARKET_MODE=agmarknet. "
            "Note: Bihar repealed APMC in 2006, so official AGMARKNET coverage in Bihar is limited."
        ),
    )
