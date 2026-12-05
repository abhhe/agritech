from fastapi import APIRouter, HTTPException

from app.schemas.market_schemes_knowledge import SchemeItem, SchemesResponse
from app.services.scheme_service import get_scheme_by_id, list_schemes

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("", response_model=SchemesResponse)
def get_all_schemes(category: str = "All", q: str = ""):
    return list_schemes(category=category, query=q)


@router.get("/{scheme_id}", response_model=SchemeItem)
def get_scheme_detail(scheme_id: str):
    scheme = get_scheme_by_id(scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    return scheme
