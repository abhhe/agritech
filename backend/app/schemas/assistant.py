from datetime import datetime
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    client_id: str = Field(..., min_length=1, max_length=64)
    conversation_id: int | None = None
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="hi", max_length=16)
    district: str = Field(default="Patna", max_length=80)
    crop: str = Field(default="", max_length=80)


class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    follow_up_questions: list[str] = []
    next_actions: list[str] = []
    language: str
    provider: str
    is_fallback: bool
    sources: list[str] = []
    tools_used: list[str] = []
    notice: str | None = None


class MessageItem(BaseModel):
    id: int
    role: str
    content: str
    language: str
    is_fallback: bool
    tools_used: str = ""
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationSummary(BaseModel):
    id: int
    title: str
    language: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationDetail(BaseModel):
    id: int
    title: str
    language: str
    messages: list[MessageItem]


class VoiceTTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1500)
    language: str = Field(default="hi", max_length=16)


class VoiceTTSResponse(BaseModel):
    provider: str
    use_browser_fallback: bool
    audio_base64: str | None = None
    mime_type: str = "audio/wav"
    notice: str | None = None
