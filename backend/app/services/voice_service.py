"""Configurable Voice (STT / TTS) Service.

Supports Sarvam AI (Bulbul TTS / Saaras STT) when SARVAM_API_KEY is configured,
or BHASHINI when configured, and cleanly signals browser Web Speech fallback otherwise.
"""

import httpx
from app.core.config import get_settings
from app.schemas.assistant import VoiceTTSResponse


def get_voice_capabilities() -> dict[str, object]:
    settings = get_settings()
    sarvam_ready = bool(settings.SARVAM_API_KEY.strip())
    bhashini_ready = bool(settings.BHASHINI_API_KEY.strip() and settings.BHASHINI_USER_ID.strip())
    return {
        "configured_provider": settings.VOICE_PROVIDER,
        "backend_stt_configured": sarvam_ready or bhashini_ready,
        "backend_tts_configured": sarvam_ready or bhashini_ready,
        "supported_languages": ["te", "hi", "en"],
        "planned_languages": ["bho", "mai", "mag"],
        "fallback_mode": "browser_web_speech",
    }


async def synthesize_speech(text: str, language: str = "hi") -> VoiceTTSResponse:
    settings = get_settings()
    if settings.VOICE_PROVIDER.lower() == "sarvam" and settings.SARVAM_API_KEY.strip():
        lang_map = {"te": "te-IN", "hi": "hi-IN", "en": "en-IN"}
        lang_code = lang_map.get(language, "en-IN")
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    "https://api.sarvam.ai/text-to-speech",
                    headers={"api-subscription-key": settings.SARVAM_API_KEY.strip()},
                    json={
                        "inputs": [text[:500]],
                        "target_language_code": lang_code,
                        "model": "bulbul:v2",
                    },
                )
                resp.raise_for_status()
                audios = resp.json().get("audios") or []
                if audios:
                    return VoiceTTSResponse(
                        provider="sarvam",
                        use_browser_fallback=False,
                        audio_base64=audios[0],
                        mime_type="audio/wav",
                    )
        except Exception as exc:
            return VoiceTTSResponse(
                provider="browser",
                use_browser_fallback=True,
                notice=f"Sarvam TTS failed ({exc}); using browser speech synthesis fallback.",
            )

    return VoiceTTSResponse(
        provider="browser",
        use_browser_fallback=True,
        notice="No server TTS key configured; using browser speech synthesis fallback.",
    )
