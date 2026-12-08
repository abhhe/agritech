from pydantic import BaseModel


class MarketPriceItem(BaseModel):
    state: str
    district: str
    market_name: str
    commodity: str
    commodity_hi: str
    variety: str = ""
    grade: str = "Not Specified"
    min_price: int
    max_price: int
    modal_price: int
    unit: str
    price_date: str
    source: str
    is_sample: bool


class MarketPricesResponse(BaseModel):
    available: bool
    is_sample: bool
    items: list[MarketPriceItem] = []
    source: str
    error_message: str | None = None


class SchemeItem(BaseModel):
    id: str
    name: str
    name_hi: str
    category: str
    description: str
    description_hi: str
    eligibility: str
    eligibility_hi: str
    benefits: str
    benefits_hi: str
    required_documents: list[str]
    application_steps: list[str]
    application_steps_hi: list[str]
    official_website: str
    last_verified: str


class SchemesResponse(BaseModel):
    items: list[SchemeItem]
    notice: str


class KnowledgeArticle(BaseModel):
    id: str
    category: str
    title: str
    title_hi: str
    summary: str
    summary_hi: str
    steps: list[str]
    steps_hi: list[str]
    bihar_note: str
    bihar_note_hi: str
    related_topics: list[str]
    source: str
    is_verified_guidance: bool = True


class KnowledgeListResponse(BaseModel):
    items: list[KnowledgeArticle]
    categories: list[str]


class SaveArticleRequest(BaseModel):
    client_id: str
    article_id: str
    title: str
    category: str
