from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import Conversation, Message
from app.schemas.assistant import (
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationSummary,
    MessageItem,
    VoiceTTSRequest,
    VoiceTTSResponse,
)
from app.services.ai_service import generate_assistant_reply
from app.services.voice_service import get_voice_capabilities, synthesize_speech

router = APIRouter(prefix="/assistant", tags=["assistant"])

SUGGESTED_QUESTIONS = {
    "hi": [
        "मेरे धान के पत्ते पीले क्यों हो रहे हैं?",
        "गेहूं की बुवाई कब करनी चाहिए?",
        "मेरी फसल में पानी कब देना चाहिए?",
        "टमाटर में बीमारी के लक्षण दिखाई दे रहे हैं।",
        "सरकारी कृषि योजना के लिए आवेदन कैसे करें?",
    ],
    "en": [
        "Why are my paddy leaves turning yellow?",
        "When should I sow Rabi wheat in Bihar?",
        "When should I irrigate my crop?",
        "I see spots on my tomato leaves.",
        "How do I apply for Bihar government farming schemes?",
    ],
    "bho": [
        "हमरा धान के पत्ता काहे पीयर हो रहल बा?",
        "गेंहू के बोवाई कब करे के चाहीं?",
        "फसल में पानी कब देवे के चाहीं?",
    ],
    "mai": [
        "हमर धानक पात किएक पियर भ रहल अछि?",
        "गहूम केर बुआई कहिया करबाक चाही?",
        "फसल मे पानि कहिया देबाक चाही?",
    ],
}


@router.get("/suggestions")
def get_suggestions(language: str = "hi"):
    lang = language if language in SUGGESTED_QUESTIONS else "hi"
    return {
        "language": lang,
        "suggestions": SUGGESTED_QUESTIONS[lang],
        "voice": get_voice_capabilities(),
    }


@router.get("/conversations", response_model=list[ConversationSummary])
def list_conversations(client_id: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return (
        db.query(Conversation)
        .filter(Conversation.client_id == client_id)
        .order_by(Conversation.updated_at.desc())
        .limit(25)
        .all()
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
        .all()
    )
    return ConversationDetail(
        id=conv.id,
        title=conv.title,
        language=conv.language,
        messages=[MessageItem.model_validate(m) for m in msgs],
    )


@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"deleted": True, "id": conversation_id}


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    conv: Conversation | None = None
    if payload.conversation_id is not None:
        conv = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
    if not conv:
        conv = Conversation(
            client_id=payload.client_id,
            title=payload.message[:60],
            language=payload.language,
        )
        db.add(conv)
        db.flush()

    past_rows = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.id.desc())
        .limit(6)
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in reversed(past_rows)]

    result = await generate_assistant_reply(
        message=payload.message,
        language=payload.language,
        district=payload.district,
        crop=payload.crop,
        history=history,
    )

    tools_csv = ",".join(result.tools_used)
    db.add(
        Message(
            conversation_id=conv.id,
            role="user",
            content=payload.message,
            language=payload.language,
            is_fallback=result.is_fallback,
            tools_used=tools_csv,
        )
    )
    db.add(
        Message(
            conversation_id=conv.id,
            role="assistant",
            content=result.reply,
            language=payload.language,
            is_fallback=result.is_fallback,
            tools_used=tools_csv,
        )
    )
    db.commit()

    return ChatResponse(
        conversation_id=conv.id,
        reply=result.reply,
        follow_up_questions=result.follow_up_questions,
        next_actions=result.next_actions,
        language=payload.language,
        provider=result.provider,
        is_fallback=result.is_fallback,
        sources=result.sources,
        tools_used=result.tools_used,
        notice=result.notice,
    )


@router.post("/voice/tts", response_model=VoiceTTSResponse)
async def text_to_speech(payload: VoiceTTSRequest):
    return await synthesize_speech(text=payload.text, language=payload.language)
