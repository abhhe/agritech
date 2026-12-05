"""Dedicated AI Farming Assistant Service (Gemini + RAG + Tool Orchestration).

Features:
- Reads GEMINI_API_KEY exclusively from backend environment variables.
- Timeout handling and bounded retries.
- RAG grounding + deterministic tools (weather, markets, schemes, knowledge).
- Asks clarifying follow-up questions when farmer context is incomplete.
- Honest fallback when GEMINI_API_KEY is not configured or fails.
"""

import asyncio
from dataclasses import dataclass, field
import httpx

from app.core.config import get_settings
from app.services.rag_service import retrieve_context
from app.services.weather_service import get_weather_for_district


@dataclass
class AssistantReply:
    reply: str
    follow_up_questions: list[str] = field(default_factory=list)
    next_actions: list[str] = field(default_factory=list)
    provider: str = "fallback"
    is_fallback: bool = True
    sources: list[str] = field(default_factory=list)
    tools_used: list[str] = field(default_factory=list)
    notice: str | None = None


def _language_instruction(lang: str) -> str:
    if lang == "hi":
        return "simple, clear Hindi (Devanagari script)"
    if lang == "bho":
        return "simple, respectful Bhojpuri (Devanagari script) using everyday Bihar farming words"
    if lang == "mai":
        return "simple, respectful Maithili (Devanagari script) using everyday Mithila farming words"
    return "simple, clear English"


def _detect_incomplete_context(message: str, crop: str, lang: str) -> list[str]:
    q = message.lower()
    mentions_crop = bool(crop) or any(
        w in q for w in ("paddy", "rice", "wheat", "maize", "tomato", "litchi", "धान", "गेहूं", "मक्का", "टमाटर", "लीची")
    )
    if not mentions_crop and len(message.strip()) < 45:
        if lang in ("hi", "bho", "mai"):
            return [
                "आप किस फसल (जैसे धान, गेहूं, मक्का, टमाटर) के बारे में पूछ रहे हैं?",
                "आपकी फसल अभी किस अवस्था में है (बुवाई, बढ़वार, फूल या दाना)?",
            ]
        return [
            "Which crop are you growing (e.g., Paddy, Wheat, Maize, Tomato)?",
            "What is the approximate growth stage of your crop?",
        ]
    return []


async def generate_assistant_reply(
    message: str,
    language: str,
    district: str,
    crop: str,
    history: list[dict[str, str]],
) -> AssistantReply:
    settings = get_settings()
    rag_chunks = retrieve_context(message, language="hi" if language in ("hi", "bho", "mai") else "en", top_k=3)
    sources = list(dict.fromkeys(str(c["source"]) for c in rag_chunks))
    tools_used: list[str] = []
    tool_notes: list[str] = []

    q = message.lower()
    if any(k in q for k in ("weather", "rain", "irrigat", "water", "मौसम", "बारिश", "सिंचाई", "पानी")):
        w = await get_weather_for_district(district)
        tools_used.append("weather_tool")
        sources.append(w.source)
        if w.available:
            tool_notes.append(f"Live Weather ({w.location}): {w.temperature_c}°C, Humidity {w.humidity_pct}%, Rain {w.rainfall_mm}mm.")
        else:
            tool_notes.append(f"Live Weather ({w.location}): Unavailable ({w.error_message}).")

    follow_ups = _detect_incomplete_context(message, crop, language)
    next_actions = (
        ["फसल रोग जांच के लिए फोटो अपलोड करें", "मौसम और सिंचाई पेज देखें"]
        if language in ("hi", "bho", "mai")
        else ["Check Crop Disease Diagnosis if leaves look damaged", "Verify local Weather & Irrigation"]
    )

    api_key = settings.GEMINI_API_KEY.strip()
    fallback_reason: str | None = None
    if not api_key:
        fallback_reason = "GEMINI_API_KEY is not configured."
    else:
        lang_desc = _language_instruction(language)
        context_text = "\n".join(
            [f"- {c['text']} ({c['source']})" for c in rag_chunks] + [f"- {t}" for t in tool_notes]
        )
        history_text = "\n".join(f"{h['role'].upper()}: {h['content']}" for h in history[-6:])

        system_prompt = (
            f"You are Kisan Saathi AI, a trustworthy agricultural companion for farmers in {district}, Bihar.\n"
            f"Respond in {lang_desc}.\n"
            "Rules:\n"
            "1. Identify the farmer's actual problem.\n"
            "2. Ask relevant follow-up questions if crop, growth stage, or symptoms are missing.\n"
            "3. Give simple step-by-step recommendations and explain WHY.\n"
            "4. Clearly state uncertainty; NEVER invent chemical/pesticide dosages.\n"
            "5. Recommend a local Krishi Vigyan Kendra (KVK) expert when needed.\n\n"
            f"Verified Reference Context:\n{context_text or 'No specific local chunk matched.'}\n\n"
            f"Recent Conversation:\n{history_text or 'None'}\n\n"
            f"Farmer Question: {message}"
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
        headers = {"x-goog-api-key": api_key}
        for attempt in range(settings.AI_MAX_RETRIES + 1):
            try:
                async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
                    resp = await client.post(
                        url,
                        headers=headers,
                        json={"contents": [{"parts": [{"text": system_prompt}]}]},
                    )
                    if resp.status_code in (400, 401, 403):
                        fallback_reason = f"Gemini API key was rejected or invalid (HTTP {resp.status_code})."
                        break
                    if resp.status_code == 404:
                        fallback_reason = f"Gemini model '{settings.GEMINI_MODEL}' was not found (HTTP 404)."
                        break
                    resp.raise_for_status()
                    reply_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                return AssistantReply(
                    reply=reply_text,
                    follow_up_questions=follow_ups,
                    next_actions=next_actions,
                    provider=f"gemini:{settings.GEMINI_MODEL}",
                    is_fallback=False,
                    sources=list(dict.fromkeys(sources)),
                    tools_used=tools_used,
                )
            except httpx.TimeoutException:
                fallback_reason = "Gemini API request timed out."
                if attempt < settings.AI_MAX_RETRIES:
                    await asyncio.sleep(0.5)
                    continue
            except Exception as exc:
                fallback_reason = f"Gemini API unavailable ({type(exc).__name__})."
                if attempt < settings.AI_MAX_RETRIES:
                    await asyncio.sleep(0.5)
                    continue

    # Honest fallback when Gemini key is missing or API failed
    hi_like = language in ("hi", "bho", "mai")
    clean_q = message.strip().lower().rstrip("!.?")
    greetings = {"hi", "hello", "hey", "namaste", "namaskar", "नमस्ते", "प्रणाम", "राम राम"}
    parts = [str(c["text"]) for c in rag_chunks] + tool_notes
    if clean_q in greetings:
        reply = (
            f"नमस्ते किसान भाई ({district})! मैं किसान साथी AI हूँ।\n"
            "आप मुझसे धान, गेहूं, मक्का, दलहन, सिंचाई, मौसम, मंडी भाव या सरकारी योजनाओं के बारे में पूछ सकते हैं।"
            if hi_like
            else f"Namaste! Welcome to Kisan Saathi AI ({district}).\n"
                 "Ask me about Bihar crops (Paddy, Wheat, Maize, Pulses), irrigation, weather, mandi prices, or government schemes."
        )
    elif parts:
        body = "\n\n".join(parts)
        reply = (
            f"[{district} — सत्यापित संदर्भ आधारित उत्तर (AI कुंजी सक्रिय नहीं है)]\n\n{body}\n\n"
            "नोट: किसी भी कीटनाशक या खाद की सटीक मात्रा के लिए नजदीकी कृषि विज्ञान केंद्र (KVK) विशेषज्ञ से सलाह लें।"
            if hi_like
            else f"[{district} — Reference-Grounded Response (Live Gemini API key not configured)]\n\n{body}\n\n"
                 "Note: Consult your local Krishi Vigyan Kendra (KVK) expert for exact chemical or fertilizer dosages."
        )
    else:
        reply = (
            f"({district}) इस विषय पर मेरे पास पर्याप्त सत्यापित जानकारी नहीं है। कृपया अपनी फसल, बीमारी के लक्षण या जिला बताएं, "
            "या नजदीकी कृषि विज्ञान केंद्र (KVK) से संपर्क करें।"
            if hi_like
            else f"({district}) I do not have enough verified information on that specific query. "
                 "Please share your crop, growth stage, and symptoms, or consult a local KVK expert."
        )

    return AssistantReply(
        reply=reply,
        follow_up_questions=follow_ups,
        next_actions=next_actions,
        provider="fallback",
        is_fallback=True,
        sources=list(dict.fromkeys(sources)),
        tools_used=tools_used,
        notice=(
            f"ऑफ़लाइन/फ़ॉलबैक मोड: {fallback_reason}"
            if hi_like
            else f"Fallback Mode: {fallback_reason} Showing verified reference guidance."
        ),
    )
