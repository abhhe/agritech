"""Crop Disease Diagnosis Service.

Uses Gemini multimodal vision ONLY when GEMINI_API_KEY is configured.
Never pretends an image was analyzed by a trained CV model when no API/model is active.
"""

import asyncio
import base64
import json
import httpx

from app.core.config import get_settings
from app.schemas.diagnosis import DiagnosisResponse


async def analyze_crop_diagnosis(
    crop: str,
    symptoms: str,
    growth_stage: str,
    image_bytes: bytes,
    mime_type: str,
) -> DiagnosisResponse:
    settings = get_settings()
    api_key = settings.GEMINI_API_KEY.strip()

    if api_key:
        prompt = (
            f"You are an agricultural assistant helping a farmer in Bihar.\n"
            f"Crop: {crop}\nGrowth stage: {growth_stage or 'Not specified'}\n"
            f"Farmer-reported symptoms: {symptoms or 'Not specified'}\n\n"
            "Analyze the uploaded crop photo and symptoms cautiously. NEVER give exact chemical/pesticide dosages.\n"
            "Return ONLY a JSON object with keys:\n"
            "possible_problem (string), confidence_or_uncertainty (string), "
            "supporting_symptoms (array of strings), alternative_causes (array of strings), "
            "immediate_safe_actions (array of strings), prevention_recommendations (array of strings), "
            "expert_confirmation_needed (boolean)."
        )
        b64_img = base64.b64encode(image_bytes).decode("ascii")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
        headers = {"x-goog-api-key": api_key}
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": mime_type, "data": b64_img}},
                    ]
                }
            ]
        }

        for attempt in range(settings.AI_MAX_RETRIES + 1):
            try:
                async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
                    resp = await client.post(url, headers=headers, json=payload)
                    if resp.status_code in (400, 401, 403, 404):
                        break
                    resp.raise_for_status()
                    raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                start = raw.find("{")
                end = raw.rfind("}") + 1
                parsed = json.loads(raw[start:end])
                return DiagnosisResponse(
                    crop=crop,
                    possible_problem=str(parsed.get("possible_problem", "Uncertain visual pattern")),
                    confidence_or_uncertainty=str(
                        parsed.get(
                            "confidence_or_uncertainty",
                            "Visual AI assessment only; confirm with a local KVK expert.",
                        )
                    ),
                    supporting_symptoms=list(parsed.get("supporting_symptoms", [])),
                    alternative_causes=list(parsed.get("alternative_causes", [])),
                    immediate_safe_actions=list(parsed.get("immediate_safe_actions", [])),
                    prevention_recommendations=list(parsed.get("prevention_recommendations", [])),
                    expert_confirmation_needed=bool(parsed.get("expert_confirmation_needed", True)),
                    is_multimodal_ai=True,
                    provider=f"gemini:{settings.GEMINI_MODEL}",
                    disclaimer=(
                        "AI visual assessment is for preliminary guidance only. "
                        "Confirm with a local KVK / agricultural officer before applying treatments."
                    ),
                )
            except Exception:
                if attempt < settings.AI_MAX_RETRIES:
                    await asyncio.sleep(0.5)
                    continue

    # Honest fallback when GEMINI_API_KEY is not configured or request fails
    sym_text = symptoms.strip() or "No text symptoms entered"
    return DiagnosisResponse(
        crop=crop,
        possible_problem=f"Visual inspection unavailable (No live AI/CV model active) — {crop} check",
        confidence_or_uncertainty=(
            "Low / Unavailable: No trained disease model or GEMINI_API_KEY is configured, "
            "so the uploaded image was validated but not analyzed by a model."
        ),
        supporting_symptoms=[
            f"Reported crop: {crop} (Stage: {growth_stage or 'Not specified'})",
            f"Farmer-noted symptoms: {sym_text}",
        ],
        alternative_causes=[
            "Nutrient deficiency (e.g., Zinc/Khaira in Paddy or Nitrogen imbalance)",
            "Fungal or bacterial leaf infection depending on local humidity",
            "Water stress or insect/pest feeding",
        ],
        immediate_safe_actions=[
            "Inspect 10-15 plants across different corners of the field.",
            "Remove severely damaged lower leaves if spreading.",
            "Do not spray unverified pesticides or guessed chemical dosages.",
        ],
        prevention_recommendations=[
            "Use Soil Health Card recommendations for balanced nutrients.",
            "Maintain proper field drainage and plant spacing.",
        ],
        expert_confirmation_needed=True,
        is_multimodal_ai=False,
        provider="unavailable",
        disclaimer=(
            "DEMO / UNAVAILABLE NOTICE: Image was NOT analyzed by a trained CV model. "
            "Please show the leaf sample to your nearest Krishi Vigyan Kendra (KVK)."
        ),
    )
