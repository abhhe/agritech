"""Grounded Gemini AI Market Advisor Service.

Explains deterministic Net Realization & Market Comparison results in Telugu, Hindi, or English.
Never invents market prices, buyer offers, or guaranteed profits.
"""

import asyncio
import json
import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import AiMarketInsight, MarketComparison
from app.schemas.mandisetu_market import (
    AiMarketAdviceRequest,
    AiMarketAdviceResponse,
    MarketOptionResult,
)
from app.services.rag_service import retrieve_context

ADVICE_DISCLAIMER = (
    "AI-generated explanation for guidance only. Figures are estimates based on available "
    "data and farmer inputs, not guaranteed mandi prices or profits."
)


def _advisor_language_instruction(lang: str) -> str:
    if lang == "te":
        return "simple, clear Telugu (Telugu script) using everyday farming and mandi terms"
    if lang == "hi":
        return "simple, clear Hindi (Devanagari script) using everyday farming and mandi terms"
    return "simple, clear English"


def _build_deterministic_fallback(
    commodity: str,
    district: str,
    quantity_qtl: float,
    options: list[MarketOptionResult],
    lang: str,
) -> str:
    if not options:
        if lang == "te":
            return f"{district} లో {commodity} కోసం ప్రస్తుత మార్కెట్ పోలిక డేటా అందుబాటులో లేదు."
        if lang == "hi":
            return f"{district} में {commodity} के लिए अभी बाज़ार तुलना डेटा उपलब्ध नहीं है।"
        return f"No market comparison data is currently available for {commodity} in {district}."

    top = options[0]
    c = top.calculation
    prov = "Sample Demo Data (Not Live)" if top.is_sample else top.source
    if lang == "te":
        return (
            f"• సిఫార్సు చేసిన మార్కెట్: {top.market_name} ({top.district}) — అంచనా నికర ఆదాయం ₹{c.net_realization:,.0f} "
            f"(క్వింటాల్‌కు ₹{c.net_per_quintal:,.0f}).\n"
            f"• లెక్క వివరాలు ({quantity_qtl} క్వింటాళ్లు): మొత్తం విలువ ₹{c.gross_value:,.0f}, "
            f"రవాణా & ఇతర ఖర్చులు ₹{c.total_expenses:,.0f}.\n"
            f"• డేటా మూలం: {prov} ({top.price_date}).\n"
            f"• గమనిక: ఇది అంచనా మాత్రమే, ఖచ్చితమైన మండి ధర లేదా లాభం కాదు."
        )
    if lang == "hi":
        return (
            f"• सर्वोत्तम विकल्प: {top.market_name} ({top.district}) — अनुमानित शुद्ध प्राप्ति ₹{c.net_realization:,.0f} "
            f"(₹{c.net_per_quintal:,.0f}/क्विंटल)।\n"
            f"• गणना ({quantity_qtl} क्विंटल): कुल मूल्य ₹{c.gross_value:,.0f}, कुल खर्च ₹{c.total_expenses:,.0f}।\n"
            f"• डेटा स्रोत: {prov} ({top.price_date})।\n"
            f"• नोट: यह केवल अनुमान है, गारंटीकृत मंडी भाव या मुनाफा नहीं।"
        )
    return (
        f"• Top Net Return Option: {top.market_name} ({top.district}) — Estimated Net Realization ₹{c.net_realization:,.0f} "
        f"(₹{c.net_per_quintal:,.0f}/qtl).\n"
        f"• Breakdown ({quantity_qtl} qtl): Gross ₹{c.gross_value:,.0f} minus total expenses ₹{c.total_expenses:,.0f}.\n"
        f"• Data Source: {prov} ({top.price_date}).\n"
        f"• Note: Estimates depend on grade, moisture, and actual transport quotes — not guaranteed profits."
    )


async def generate_market_advice(
    db: Session, req: AiMarketAdviceRequest
) -> AiMarketAdviceResponse:
    settings = get_settings()
    options = req.ranked_options
    commodity = req.commodity
    district = req.origin_district
    quantity_qtl = req.quantity_qtl

    if req.comparison_id is not None and not options:
        comp = (
            db.query(MarketComparison)
            .filter(MarketComparison.id == req.comparison_id)
            .first()
        )
        if comp:
            commodity = comp.commodity
            district = comp.origin_district
            quantity_qtl = comp.quantity_qtl
            raw_list = json.loads(comp.results_json or "[]")
            options = [MarketOptionResult(**item) for item in raw_list]

    rag_lang = "hi" if req.language == "hi" else "en"
    rag_chunks = retrieve_context(f"{commodity} selling grading storage", language=rag_lang, top_k=2)
    sources = list(dict.fromkeys([o.source for o in options] + [str(c["source"]) for c in rag_chunks]))

    api_key = settings.GEMINI_API_KEY.strip()
    if api_key and options:
        compact_options = [
            {
                "rank": o.rank,
                "market": o.market_name,
                "district": o.district,
                "grade": o.grade,
                "modal_price_qtl": o.calculation.modal_price_per_qtl,
                "gross_value": o.calculation.gross_value,
                "transport_cost": o.calculation.transport_cost,
                "handling_and_fees": round(o.calculation.handling_cost + o.calculation.market_charges, 2),
                "net_realization": o.calculation.net_realization,
                "net_per_qtl": o.calculation.net_per_quintal,
                "is_sample": o.is_sample,
                "source": o.source,
                "price_date": o.price_date,
            }
            for o in options[:5]
        ]
        rag_text = "\n".join(f"- {c['text']}" for c in rag_chunks) or "None"
        prompt = (
            f"You are MANDISETU AI Market Advisor helping a farmer in {district}.\n"
            f"Respond in {_advisor_language_instruction(req.language)}.\n"
            "STRICT RULES:\n"
            "1. ONLY use the deterministic numbers in VERIFIED COMPARISON DATA. NEVER invent prices or costs.\n"
            "2. Explain which market gives the best estimated net realization and why (headline price vs transport/fees).\n"
            "3. Mention whether data is Sample Demo or Live AGMARKNET.\n"
            "4. Mention key risks (moisture/grade deductions, price changes, transport variance).\n"
            "5. End with a brief reminder that estimates are not guaranteed profits.\n\n"
            f"Commodity: {commodity} | Grade: {req.grade} | Quantity: {quantity_qtl} Quintals\n"
            f"VERIFIED COMPARISON DATA:\n{json.dumps(compact_options, ensure_ascii=False)}\n\n"
            f"Reference Context:\n{rag_text}\n"
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
        headers = {"x-goog-api-key": api_key}
        for attempt in range(settings.AI_MAX_RETRIES + 1):
            try:
                async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
                    resp = await client.post(
                        url,
                        headers=headers,
                        json={"contents": [{"parts": [{"text": prompt}]}]},
                    )
                    if resp.status_code in (400, 401, 403, 404):
                        break
                    resp.raise_for_status()
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                db.add(
                    AiMarketInsight(
                        comparison_id=req.comparison_id,
                        client_id=req.client_id,
                        commodity=commodity,
                        district=district,
                        language=req.language,
                        insight_text=text,
                        provider=f"gemini:{settings.GEMINI_MODEL}",
                        is_fallback=False,
                        disclaimer=ADVICE_DISCLAIMER,
                    )
                )
                db.commit()
                return AiMarketAdviceResponse(
                    advice=text,
                    provider=f"gemini:{settings.GEMINI_MODEL}",
                    is_fallback=False,
                    sources=sources,
                    disclaimer=ADVICE_DISCLAIMER,
                )
            except Exception:
                if attempt < settings.AI_MAX_RETRIES:
                    await asyncio.sleep(0.5)
                    continue

    fallback_text = _build_deterministic_fallback(
        commodity=commodity,
        district=district,
        quantity_qtl=quantity_qtl,
        options=options,
        lang=req.language,
    )
    db.add(
        AiMarketInsight(
            comparison_id=req.comparison_id,
            client_id=req.client_id,
            commodity=commodity,
            district=district,
            language=req.language,
            insight_text=fallback_text,
            provider="deterministic-fallback",
            is_fallback=True,
            disclaimer=ADVICE_DISCLAIMER,
        )
    )
    db.commit()
    return AiMarketAdviceResponse(
        advice=fallback_text,
        provider="deterministic-fallback",
        is_fallback=True,
        sources=sources,
        disclaimer=ADVICE_DISCLAIMER,
    )
