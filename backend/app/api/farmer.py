from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.auth import get_optional_user
from app.database.session import get_db
from app.models.entities import (
    BuyerOffer,
    Farm,
    FarmerProfile,
    ProduceListing,
    SellingOrder,
    SellingRequest,
    User,
    UserPreference,
)
from app.schemas.farmer import (
    FarmerProfileResponse,
    FarmerProfileUpdate,
    UserPreferencesUpdate,
)

router = APIRouter(prefix="/farmer", tags=["farmer"])


def _get_or_create_profile(db: Session, client_id: str) -> FarmerProfile:
    profile = db.query(FarmerProfile).filter(FarmerProfile.client_id == client_id).first()
    if not profile:
        profile = FarmerProfile(client_id=client_id)
        db.add(profile)
        db.flush()
        db.add(Farm(profile_id=profile.id))
        db.commit()
        db.refresh(profile)
    return profile


@router.get("/profile", response_model=FarmerProfileResponse)
def get_profile(
    client_id: str = Query(..., min_length=2, max_length=64),
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    profile = _get_or_create_profile(db, client_id)
    if profile.user_id and (not user or user.id != profile.user_id):
        raise HTTPException(status_code=403, detail="Authentication required for this farmer profile.")
    farm = profile.farms[0] if profile.farms else None
    return FarmerProfileResponse(
        client_id=profile.client_id,
        name=profile.name,
        preferred_language=profile.preferred_language,
        village=profile.village,
        district=profile.district,
        primary_crop=profile.primary_crop,
        crops_grown=profile.crops_grown,
        land_area_acres=farm.land_area_acres if farm else 2.0,
        soil_type=farm.soil_type if farm else "Young Alluvium (Khadar)",
        irrigation_available=farm.irrigation_available if farm else "Tubewell",
        consent_given=profile.consent_given,
        updated_at=profile.updated_at,
    )


@router.put("/profile", response_model=FarmerProfileResponse)
def update_profile(
    payload: FarmerProfileUpdate,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    profile = _get_or_create_profile(db, payload.client_id)
    if profile.user_id and (not user or user.id != profile.user_id):
        raise HTTPException(status_code=403, detail="Authentication required to update this profile.")

    profile.name = payload.name
    profile.preferred_language = payload.preferred_language
    profile.village = payload.village
    profile.district = payload.district
    profile.primary_crop = payload.primary_crop
    profile.crops_grown = payload.crops_grown
    profile.consent_given = payload.consent_given

    farm = profile.farms[0] if profile.farms else Farm(profile_id=profile.id)
    if not profile.farms:
        db.add(farm)
    farm.district = payload.district
    farm.village = payload.village
    farm.land_area_acres = payload.land_area_acres
    farm.soil_type = payload.soil_type
    farm.irrigation_available = payload.irrigation_available

    db.commit()
    db.refresh(profile)
    return FarmerProfileResponse(
        client_id=profile.client_id,
        name=profile.name,
        preferred_language=profile.preferred_language,
        village=profile.village,
        district=profile.district,
        primary_crop=profile.primary_crop,
        crops_grown=profile.crops_grown,
        land_area_acres=farm.land_area_acres,
        soil_type=farm.soil_type,
        irrigation_available=farm.irrigation_available,
        consent_given=profile.consent_given,
        updated_at=profile.updated_at,
    )


@router.get("/preferences")
def get_preferences(client_id: str = Query(..., min_length=2), db: Session = Depends(get_db)):
    pref = db.query(UserPreference).filter(UserPreference.client_id == client_id).first()
    if not pref:
        pref = UserPreference(client_id=client_id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return {
        "client_id": pref.client_id,
        "language": pref.language,
        "offline_sync_enabled": pref.offline_sync_enabled,
        "voice_enabled": pref.voice_enabled,
    }


@router.get("/dashboard")
def get_farmer_dashboard(
    client_id: str = Query(..., min_length=2),
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.client_id == client_id).first()
    if profile and profile.user_id and (not user or user.id != profile.user_id):
        raise HTTPException(status_code=403, detail="Authentication required.")
    if not profile:
        return {
            "produce_count": 0,
            "open_requests": 0,
            "pending_offers": 0,
            "active_orders": 0,
        }
    produce_count = (
        db.query(ProduceListing)
        .filter(ProduceListing.farmer_profile_id == profile.id)
        .count()
    )
    req_ids = [
        r.id
        for r in db.query(SellingRequest.id)
        .filter(SellingRequest.farmer_profile_id == profile.id)
        .all()
    ]
    open_requests = (
        db.query(SellingRequest)
        .filter(
            SellingRequest.farmer_profile_id == profile.id,
            SellingRequest.status.in_(["open", "offer_received"]),
        )
        .count()
    )
    pending_offers = (
        db.query(BuyerOffer)
        .filter(
            BuyerOffer.selling_request_id.in_(req_ids),
            BuyerOffer.status == "pending",
        )
        .count()
        if req_ids
        else 0
    )
    active_orders = (
        db.query(SellingOrder)
        .filter(SellingOrder.farmer_profile_id == profile.id)
        .count()
    )
    return {
        "produce_count": produce_count,
        "open_requests": open_requests,
        "pending_offers": pending_offers,
        "active_orders": active_orders,
    }


@router.put("/preferences")
def update_preferences(payload: UserPreferencesUpdate, db: Session = Depends(get_db)):
    pref = db.query(UserPreference).filter(UserPreference.client_id == payload.client_id).first()
    if not pref:
        pref = UserPreference(**payload.model_dump())
        db.add(pref)
    else:
        pref.language = payload.language
        pref.offline_sync_enabled = payload.offline_sync_enabled
        pref.voice_enabled = payload.voice_enabled
    db.commit()
    return {
        "client_id": pref.client_id,
        "language": pref.language,
        "offline_sync_enabled": pref.offline_sync_enabled,
        "voice_enabled": pref.voice_enabled,
    }


@router.get("/dashboard")
def get_farmer_dashboard(
    client_id: str = Query(..., min_length=2),
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.client_id == client_id).first()
    if profile and profile.user_id and (not user or user.id != profile.user_id):
        raise HTTPException(status_code=403, detail="Authentication required.")
    if not profile:
        return {
            "produce_count": 0,
            "open_requests": 0,
            "pending_offers": 0,
            "active_orders": 0,
        }
    produce_count = (
        db.query(ProduceListing)
        .filter(ProduceListing.farmer_profile_id == profile.id)
        .count()
    )
    req_ids = [
        r.id
        for r in db.query(SellingRequest.id)
        .filter(SellingRequest.farmer_profile_id == profile.id)
        .all()
    ]
    open_requests = (
        db.query(SellingRequest)
        .filter(
            SellingRequest.farmer_profile_id == profile.id,
            SellingRequest.status.in_(["open", "offer_received"]),
        )
        .count()
    )
    pending_offers = (
        db.query(BuyerOffer)
        .filter(
            BuyerOffer.selling_request_id.in_(req_ids),
            BuyerOffer.status == "pending",
        )
        .count()
        if req_ids
        else 0
    )
    active_orders = (
        db.query(SellingOrder)
        .filter(SellingOrder.farmer_profile_id == profile.id)
        .count()
    )
    return {
        "produce_count": produce_count,
        "open_requests": open_requests,
        "pending_offers": pending_offers,
        "active_orders": active_orders,
    }
