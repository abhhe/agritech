from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import get_current_user, require_role
from app.database.session import get_db
from app.models.entities import BuyerDemand, BuyerProfile, FarmerProfile, ProduceListing, User
from app.schemas.trade import (
    BuyerDemandCreate,
    BuyerDemandItem,
    BuyerProfileItem,
    BuyerProfileUpsert,
    ProduceCreate,
    ProduceItem,
)

router = APIRouter(tags=["buyers_and_produce"])


@router.post("/produce", response_model=ProduceItem)
def create_produce_listing(
    payload: ProduceCreate,
    user: User = Depends(require_role("farmer", "fpo_admin")),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
    if not profile:
        profile = FarmerProfile(
            client_id=f"user-{user.id}-{user.username}",
            user_id=user.id,
            name=user.username,
            district=payload.district,
        )
        db.add(profile)
        db.flush()
    item = ProduceListing(
        farmer_profile_id=profile.id,
        commodity=payload.commodity,
        variety=payload.variety,
        grade=payload.grade,
        quantity_qtl=payload.quantity_qtl,
        expected_price_per_qtl=payload.expected_price_per_qtl,
        district=payload.district,
        status="available",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/produce", response_model=list[ProduceItem])
def list_produce(
    mine_only: bool = False,
    commodity: str = "All",
    district: str = "All",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ProduceListing)
    if mine_only:
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not profile:
            return []
        q = q.filter(ProduceListing.farmer_profile_id == profile.id)
    else:
        q = q.filter(ProduceListing.status == "available")

    if commodity and commodity.lower() != "all":
        q = q.filter(ProduceListing.commodity.ilike(commodity))
    if district and district.lower() != "all":
        q = q.filter(ProduceListing.district.ilike(district))
    return q.order_by(ProduceListing.id.desc()).limit(50).all()


@router.post("/buyers/profile", response_model=BuyerProfileItem)
def upsert_buyer_profile(
    payload: BuyerProfileUpsert,
    user: User = Depends(require_role("buyer")),
    db: Session = Depends(get_db),
):
    bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
    if not bp:
        bp = BuyerProfile(
            user_id=user.id,
            business_name=payload.business_name,
            buyer_type=payload.buyer_type,
            license_or_gst=payload.license_or_gst,
            state=payload.state,
            district=payload.district,
            verification_status="pending",
            is_demo=payload.is_demo,
        )
        db.add(bp)
    else:
        license_changed = bp.license_or_gst != payload.license_or_gst
        bp.business_name = payload.business_name
        bp.buyer_type = payload.buyer_type
        bp.license_or_gst = payload.license_or_gst
        bp.state = payload.state
        bp.district = payload.district
        bp.is_demo = payload.is_demo
        if license_changed:
            bp.verification_status = "pending"
            bp.verified_by_admin_id = None
            bp.verified_at = None
    db.commit()
    db.refresh(bp)
    return bp


@router.get("/buyers/profile/me", response_model=BuyerProfileItem | None)
def get_my_buyer_profile(
    user: User = Depends(require_role("buyer")),
    db: Session = Depends(get_db),
):
    return db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()


@router.get("/buyers/demands", response_model=list[BuyerDemandItem])
def list_buyer_demands(
    commodity: str = "All",
    grade: str = "All",
    verified_only: bool = True,
    db: Session = Depends(get_db),
):
    q = (
        db.query(BuyerDemand, BuyerProfile)
        .join(BuyerProfile, BuyerDemand.buyer_id == BuyerProfile.id)
        .filter(BuyerDemand.status == "open")
    )
    if verified_only:
        q = q.filter(
            BuyerProfile.verification_status == "verified",
            BuyerProfile.is_demo.is_(False),
        )
    if commodity and commodity.lower() != "all":
        q = q.filter(BuyerDemand.commodity.ilike(commodity))
    if grade and grade.lower() != "all":
        q = q.filter(BuyerDemand.grade.ilike(grade))

    rows = q.order_by(BuyerDemand.id.desc()).limit(50).all()
    return [
        BuyerDemandItem(
            id=d.id,
            buyer_id=b.id,
            business_name=b.business_name,
            buyer_type=b.buyer_type,
            verification_status=b.verification_status,
            is_demo=b.is_demo,
            commodity=d.commodity,
            grade=d.grade,
            required_quantity_qtl=d.required_quantity_qtl,
            offered_price_per_qtl=d.offered_price_per_qtl,
            delivery_location=d.delivery_location,
            valid_until=d.valid_until,
            status=d.status,
            created_at=d.created_at,
        )
        for d, b in rows
    ]


@router.post("/buyers/demands", response_model=BuyerDemandItem)
def create_buyer_demand(
    payload: BuyerDemandCreate,
    user: User = Depends(require_role("buyer")),
    db: Session = Depends(get_db),
):
    bp = db.query(BuyerProfile).filter(BuyerProfile.user_id == user.id).first()
    if not bp:
        raise HTTPException(status_code=400, detail="Create a buyer profile first.")
    if bp.verification_status != "verified":
        raise HTTPException(
            status_code=403,
            detail="Only admin-verified buyers can publish live buyer demands.",
        )

    demand = BuyerDemand(
        buyer_id=bp.id,
        commodity=payload.commodity,
        grade=payload.grade,
        required_quantity_qtl=payload.required_quantity_qtl,
        offered_price_per_qtl=payload.offered_price_per_qtl,
        delivery_location=payload.delivery_location,
        valid_until=payload.valid_until,
        status="open",
    )
    db.add(demand)
    db.commit()
    db.refresh(demand)
    return BuyerDemandItem(
        id=demand.id,
        buyer_id=bp.id,
        business_name=bp.business_name,
        buyer_type=bp.buyer_type,
        verification_status=bp.verification_status,
        is_demo=bp.is_demo,
        commodity=demand.commodity,
        grade=demand.grade,
        required_quantity_qtl=demand.required_quantity_qtl,
        offered_price_per_qtl=demand.offered_price_per_qtl,
        delivery_location=demand.delivery_location,
        valid_until=demand.valid_until,
        status=demand.status,
        created_at=demand.created_at,
    )
