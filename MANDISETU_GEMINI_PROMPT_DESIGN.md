# MANDISETU — Gemini AI Market Advisor & Prompt Design

**Service Module (Proposed):** `backend/app/services/market_advisor_service.py` (extending the `httpx` Gemini REST client pattern from `backend/app/services/ai_service.py`)  
**Model:** `gemini-3.5-flash-lite` (via `settings.GEMINI_MODEL`, backend-only `GEMINI_API_KEY`)

---

## 1. Core Architectural Guardrails

1. **Deterministic Math First:** `net_realization_service.py` computes all financial values (`gross_value`, `transport_cost`, `handling_cost`, `market_charges`, `net_realization`, `net_per_quintal`) **before** Gemini is called.
2. **No Invented Numbers:** Gemini receives the pre-computed JSON and is strictly forbidden from inventing market prices, buyer offers, or transport rates.
3. **Explicit Uncertainty & Non-Guarantee:** Every response must state whether the underlying data is live AGMARKNET, cached, or sample demonstration data, and must clarify that estimates are **not** guaranteed prices or profits.
4. **Honest Fallback:** If `GEMINI_API_KEY` is missing, times out (`AI_TIMEOUT_SECONDS=20.0`), or returns HTTP 400/401/403/404, the backend returns a deterministic template explanation built directly from the ranked comparison data (`is_fallback=True`).

---

## 2. Context Construction Pipeline

When `POST /api/markets/ai-advice` is called:
1. Load the `MarketComparison` record (or inline ranked options) containing:
   - `commodity`, `grade`, `quantity_qtl`, `origin_district`
   - `ranked_options[]` (each with `market_name`, `source`, `price_date`, `is_sample`, `modal_price`, `gross_value`, `total_expenses`, `net_realization`, `net_per_quintal`)
   - `highest_headline_option` vs. `best_net_option`
2. Retrieve up to 2 relevant market/grading/FPO knowledge chunks from `rag_service.py` (e.g., moisture/grading deductions, FPO collective selling benefits).
3. Include active verified buyer demand summary (if any) clearly labeled with `verification_status`.
4. Inject target language instruction:
   - `te`: `"simple, clear Telugu (Telugu script) using everyday farming and mandi terms"`
   - `hi`: `"simple, clear Hindi (Devanagari script) using everyday farming and mandi terms"`
   - `en`: `"simple, clear English"`

---

## 3. Sample System Prompt & User Prompt

### System Prompt Template
```text
You are MANDISETU AI Market Advisor, a transparent agricultural market assistant helping farmers in {district}, {state}.
Respond in {language_instruction}.

STRICT RULES:
1. ONLY use the deterministic numbers provided in the VERIFIED COMPARISON DATA below. NEVER invent, modify, or guess prices, transport costs, or profits.
2. Explain clearly WHICH selling option gives the highest estimated net realization and WHY (comparing headline price vs. transport, handling, and mandi charges).
3. Highlight key cost drivers and risks (e.g., price volatility, grade/moisture deductions, transit distance, or whether the data is Sample/Cached vs. Live AGMARKNET).
4. State clearly if any information is incomplete (e.g., estimated transport distance or unverified buyer demand).
5. End with a short reminder: "These are estimated calculations based on available data, not guaranteed mandi prices or profits."
```

### User Prompt Template (Constructed by Backend)
```text
Farmer Context:
- Location: {origin_district}, {state}
- Commodity: {commodity} | Grade: {grade} | Quantity: {quantity_qtl} Quintals

VERIFIED COMPARISON DATA (Computed Deterministically):
{ranked_options_json}

Highest Headline Price Option: {highest_headline_label} (₹{highest_headline_price}/qtl)
Best Net Realization Option: {best_net_label} (Net ₹{best_net_total}, ₹{best_net_per_qtl}/qtl)
Data Provenance: {provenance_summary} (contains_sample_data={contains_sample})

Relevant Market/Grading Context:
{rag_chunks_text}

Explain the best selling strategy for this farmer in 4-5 short, easy-to-read bullet points.
```

---

## 4. Fallback & Error Handling Strategy

- **API Timeout / 5xx:** Retry up to `settings.AI_MAX_RETRIES` (default `2`) with `0.5s` delay.
- **Missing Key / 4xx / Exhausted Retries:** Generate a structured deterministic summary in `te`/`hi`/`en` stating:
  - Top option name and exact `net_realization` (`₹`)
  - Comparison against #2 option (`+₹X` better net return)
  - Data source (`Live AGMARKNET` vs. `Sample Demo`)
  - Standard non-guarantee disclaimer (`is_fallback=True`, `provider="deterministic-fallback"`).
