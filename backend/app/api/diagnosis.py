from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.entities import CropDiagnosis
from app.schemas.diagnosis import DiagnosisHistoryItem, DiagnosisResponse
from app.services.diagnosis_service import analyze_crop_diagnosis

router = APIRouter(prefix="/diagnosis", tags=["diagnosis"])

ALLOWED_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def _is_valid_image_bytes(data: bytes) -> bool:
    """Verify actual image magic bytes (JPEG, PNG, WebP) to block spoofed uploads."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if data.startswith(b"\xff\xd8\xff"):
        return True
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return True
    return False


@router.get("/history", response_model=list[DiagnosisHistoryItem])
def get_diagnosis_history(client_id: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return (
        db.query(CropDiagnosis)
        .filter(CropDiagnosis.client_id == client_id)
        .order_by(CropDiagnosis.id.desc())
        .limit(25)
        .all()
    )


@router.post("/analyze", response_model=DiagnosisResponse)
async def analyze_crop(
    crop: str = Form(...),
    symptoms: str = Form(""),
    growth_stage: str = Form(""),
    client_id: str = Form("guest"),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    fname = (image.filename or "").lower()
    is_img_ct = bool(image.content_type and image.content_type.startswith("image/"))
    if not is_img_ct and not fname.endswith(ALLOWED_EXTS):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload a JPG, PNG, or WebP crop photo.",
        )

    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")

    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(image_bytes) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds {settings.MAX_UPLOAD_MB} MB upload limit.",
        )

    if not _is_valid_image_bytes(image_bytes):
        raise HTTPException(
            status_code=400,
            detail="Invalid image content. File does not match JPEG, PNG, or WebP format.",
        )

    result = await analyze_crop_diagnosis(
        crop=crop,
        symptoms=symptoms,
        growth_stage=growth_stage,
        image_bytes=image_bytes,
        mime_type=image.content_type or "image/jpeg",
    )

    db.add(
        CropDiagnosis(
            client_id=client_id,
            crop=crop,
            growth_stage=growth_stage,
            symptoms=symptoms,
            filename=image.filename or "leaf.jpg",
            possible_problem=result.possible_problem[:200],
            uncertainty_note=result.confidence_or_uncertainty,
            expert_needed=result.expert_confirmation_needed,
            is_fallback=not result.is_multimodal_ai,
        )
    )
    db.commit()
    return result
