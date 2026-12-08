from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import require_role
from app.database.session import get_db
from app.models.entities import (
    BuyerProfile,
    CachedMarketRecord,
    SellingOrder,
    User,
)
from app.schemas.trade import BuyerProfileItem, BuyerVerifyUpdate

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/verifications", response_model=list[BuyerProfileItem])
def list_buyer_verifications(
    status: str = "pending",
    _: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    q = db.query(BuyerProfile)
    if status and status.lower() != "all":
        q = q.filter(BuyerProfile.verification_status == status)
    return q.order_by(BuyerProfile.id.desc()).limit(50).all()


@router.patch("/buyers/{buyer_id}/verify", response_model=BuyerProfileItem)
def verify_buyer(
    buyer_id: int,
    payload: BuyerVerifyUpdate,
    admin_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    bp = db.query(BuyerProfile).filter(BuyerProfile.id == buyer_id).first()
    if not bp:
        raise HTTPException(status_code=404, detail="Buyer profile not found.")
    bp.verification_status = payload.status
    bp.verification_notes = payload.notes
    bp.verified_by_admin_id = admin_user.id
    bp.verified_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(bp)
    return bp


@router.get("/monitoring")
def get_admin_monitoring(
    _: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    latest_cache = (
        db.query(CachedMarketRecord)
        .filter(CachedMarketRecord.is_sample.is_(False))
        .order_by(CachedMarketRecord.fetched_at.desc())
        .first()
    )
    return {
        "cached_live_market_records": db.query(CachedMarketRecord)
        .filter(CachedMarketRecord.is_sample.is_(False))
        .count(),
        "latest_market_fetch": latest_cache.fetched_at if latest_cache else None,
        "pending_buyers": db.query(BuyerProfile)
        .filter(BuyerProfile.verification_status == "pending")
        .count(),
        "verified_buyers": db.query(BuyerProfile)
        .filter(BuyerProfile.verification_status == "verified")
        .count(),
        "demo_buyers": db.query(BuyerProfile)
        .filter(BuyerProfile.is_demo.is_(True))
        .count(),
        "total_orders": db.query(SellingOrder).count(),
        "disputed_orders": db.query(SellingOrder)
        .filter(SellingOrder.order_status == "disputed")
        .count(),
    }
