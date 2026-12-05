from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import SavedArticle
from app.schemas.market_schemes_knowledge import (
    KnowledgeArticle,
    KnowledgeListResponse,
    SaveArticleRequest,
)
from app.services.knowledge_service import get_article, list_articles

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("", response_model=KnowledgeListResponse)
def get_knowledge_articles(category: str = "All", q: str = ""):
    return list_articles(category=category, query=q)


@router.get("/saved/list")
def get_saved_articles(client_id: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    rows = (
        db.query(SavedArticle)
        .filter(SavedArticle.client_id == client_id)
        .order_by(SavedArticle.id.desc())
        .all()
    )
    return [
        {"id": r.id, "article_id": r.article_id, "title": r.title, "category": r.category}
        for r in rows
    ]


@router.post("/save")
def save_article(payload: SaveArticleRequest, db: Session = Depends(get_db)):
    existing = (
        db.query(SavedArticle)
        .filter(
            SavedArticle.client_id == payload.client_id,
            SavedArticle.article_id == payload.article_id,
        )
        .first()
    )
    if existing:
        return {"saved": True, "id": existing.id}
    row = SavedArticle(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"saved": True, "id": row.id}


@router.get("/{article_id}", response_model=KnowledgeArticle)
def get_article_detail(article_id: str):
    article = get_article(article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Knowledge article not found.")
    return article
