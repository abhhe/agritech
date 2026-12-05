from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import Recommendation
from app.schemas.recommendations import (
    SavedRecommendationItem,
    SavedRecommendationRequest,
    SmartRecommendationRequest,
    SmartRecommendationResponse,
)
from app.services.recommendation_service import generate_smart_recommendations

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("/generate", response_model=SmartRecommendationResponse)
async def generate_recommendations(payload: SmartRecommendationRequest):
    return await generate_smart_recommendations(payload)


@router.get("", response_model=list[SavedRecommendationItem])
def list_saved_recommendations(client_id: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return (
        db.query(Recommendation)
        .filter(Recommendation.client_id == client_id, Recommendation.is_saved.is_(True))
        .order_by(Recommendation.id.desc())
        .limit(30)
        .all()
    )


@router.post("/save", response_model=SavedRecommendationItem)
def save_recommendation(payload: SavedRecommendationRequest, db: Session = Depends(get_db)):
    rec = Recommendation(**payload.model_dump(), is_saved=True)
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/{rec_id}")
def delete_recommendation(rec_id: int, db: Session = Depends(get_db)):
    rec = db.query(Recommendation).filter(Recommendation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True, "id": rec_id}
