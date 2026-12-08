# MANDISETU — P0 Implementation Report

**Project:** MANDISETU — AI-Powered Agricultural Market Intelligence Platform  
**Base Repository:** `https://github.com/abhhe/agritech` (Kisan Saathi AI)  
**Scope Completed:** P0 Only (Stages 1, 2, and 3 of `MANDISETU_IMPLEMENTATION_ROADMAP.md`)  
**Status:** P0 Complete — P1 and P2 intentionally deferred pending user approval.

---

## 1. Features Implemented (P0)

1. **MANDISETU Identity, Navigation & Telugu Localization (P0.1 & P0.3):**
   - Rebranded application title, header, landing page, and translation dictionaries to **MANDISETU**.
   - Added full **Telugu (`te`)** UI translations (`frontend/src/translations/te.ts`) alongside Hindi (`hi`) and English (`en`), plus `te-IN` voice support in `voice_service.py`.
   - Updated primary desktop and mobile navigation (`Layout.tsx`) to focus on `Home`, `Dashboard`, `Mandi Prices`, `Compare & Net Return`, `Buyers`, `Orders & Payments`, `AI Advisor`, `Profile`, and `Admin` (for admin users).
   - Preserved all legacy agronomy routes (`/diagnosis`, `/recommendations`, `/knowledge`, `/weather`, `/schemes`) in `App.tsx` and backend routers without deleting any files or breaking dependencies.
2. **Role-Based Access Control (P0.2):**
   - Added `role` (`farmer`, `fpo_admin`, `buyer`, `admin`), `phone`, and `is_active` to `User` (`backend/app/models/entities.py`).
   - Updated HMAC-signed session tokens (`security.py`) and added `get_current_user` / `require_role` dependencies (`auth.py`).
   - Added role selection (`farmer`, `buyer`, `fpo_admin`) on registration in `Profile.tsx`.
3. **Enhanced Market Price Intelligence (P0.4):**
   - Added `variety`, `grade`, and `market_id` support to `cached_market_records` and `MarketPriceItem`.
   - Added Tier 2 DB cache fallback (`AGMARKNET (Cached)`, 48h window) in `market_service.py` when live AGMARKNET fails, while strictly separating `is_sample=True` demonstration data from live/cached data.
   - Extended `MandiPrices.tsx` with a `Grade` filter and `"Calculate Net Return →"` shortcut.
4. **Deterministic Net Realization & Market Comparison Engine (P0.5 & P0.7):**
   - Built `backend/app/services/net_realization_service.py` with deterministic Python math for `gross_value`, `transport_cost`, `handling_cost`, `market_charges`, `other_expenses`, `total_expenses`, `net_realization`, `net_per_quintal`, and `cost_per_quintal`.
   - Built `/api/markets/net-realization` and `/api/markets/compare`, ranking mandi and verified buyer options by **net realization** rather than headline price, and flagging when the highest headline price differs from the best net return.
   - Built `frontend/src/pages/MarketComparison.tsx`.
5. **Grounded Gemini AI Market Advisor (P0.6):**
   - Built `backend/app/services/market_advisor_service.py` (`/api/markets/ai-advice`) following `MANDISETU_GEMINI_PROMPT_DESIGN.md`.
   - Injects pre-computed deterministic comparison JSON into Gemini, enforces non-guarantee disclaimers, supports `te`/`hi`/`en`, and provides a deterministic fallback when `GEMINI_API_KEY` is absent or fails.
6. **Verified Buyer Marketplace, Admin Verification & Order/Transaction Flow (P0.8 & P0.9):**
   - Built `backend/app/api/buyers.py`, `backend/app/api/orders.py`, `backend/app/api/admin.py`, and `GET /api/farmer/dashboard`.
   - Enforced strict admin verification: unverified buyers (`pending`/`rejected`) cannot publish live demands or submit offers (`403 Forbidden`).
   - Implemented end-to-end selling flow: Produce Listing → Selling Request → Buyer Offer → Accept/Reject → Selling Order → Dispatch/Delivery Tracking → Payment Status update.
   - Built `BuyerMarketplace.tsx`, `OrdersTransactions.tsx`, `AdminVerification.tsx`, and updated `Dashboard.tsx`.

---

## 2. Features Already Present and Reused

- PBKDF2-HMAC-SHA256 password hashing, HMAC session tokens, token revocation, and persistent sliding-window rate limiting (`backend/app/core/security.py`).
- FastAPI app lifecycle, CORS middleware, `/health`, and `/api/status` (`backend/app/main.py`, `backend/app/api/health.py`).
- AGMARKNET `data.gov.in` fetcher and 7-day cache pruning (`backend/app/services/market_service.py`).
- TF-IDF RAG retrieval (`backend/app/services/rag_service.py`) and Gemini REST `httpx` pattern (`backend/app/services/ai_service.py`).
- IndexedDB offline caching, sync queue, service worker (`frontend/src/services/db.ts`, `frontend/public/sw.js`), and `FormattedText.tsx`.

---

## 3. Files Created

- `backend/app/schemas/mandisetu_market.py`
- `backend/app/schemas/trade.py`
- `backend/app/services/net_realization_service.py`
- `backend/app/services/market_advisor_service.py`
- `backend/app/api/buyers.py`
- `backend/app/api/orders.py`
- `backend/app/api/admin.py`
- `frontend/src/translations/te.ts`
- `frontend/src/pages/MarketComparison.tsx`
- `frontend/src/pages/BuyerMarketplace.tsx`
- `frontend/src/pages/OrdersTransactions.tsx`
- `frontend/src/pages/AdminVerification.tsx`
- `MANDISETU_P0_IMPLEMENTATION_REPORT.md`

---

## 4. Files Modified

- **Backend:** `backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/models/entities.py`, `backend/app/database/session.py`, `backend/app/schemas/farmer.py`, `backend/app/schemas/market_schemes_knowledge.py`, `backend/app/api/auth.py`, `backend/app/api/farmer.py`, `backend/app/api/markets.py`, `backend/app/services/market_service.py`, `backend/app/services/voice_service.py`, `backend/app/main.py`
- **Frontend:** `frontend/src/translations/en.ts`, `hi.ts`, `bho.ts`, `mai.ts`, `index.ts`, `frontend/src/context/useApp.ts`, `AppContext.tsx`, `frontend/src/components/Layout.tsx`, `frontend/src/services/api.ts`, `frontend/src/App.tsx`, `frontend/src/pages/Landing.tsx`, `Dashboard.tsx`, `MandiPrices.tsx`, `Profile.tsx`
- **Tests:** `tests/test_api.py`, `frontend/src/App.test.tsx`

---

## 5. Database Changes & Migration Details

- **Additive Column Migrations (`backend/app/database/session.py` -> `_run_additive_migrations`):** Safely adds `role`, `phone`, `is_active` to `users`; `state` to `farmer_profiles`; `market_id`, `variety`, `grade` to `cached_market_records` without deleting existing data.
- **New Tables Created (`backend/app/models/entities.py`):** `markets`, `transport_cost_rules`, `market_comparisons`, `ai_market_insights`, `produce_listings`, `buyer_profiles`, `buyer_demands`, `selling_requests`, `buyer_offers`, `selling_orders`, `delivery_tracking`, `transactions`.
- **Reference Seed Data (`_seed_reference_markets`):** Seeds 4 Bihar reference markets (`Patna City Mandi`, `Sasaram Market`, `Gulabbagh Market`, `Muzaffarpur Market`) and transport cost rules (no fabricated market prices).

---

## 6. API Endpoints Added or Modified

- **Modified:** `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/markets`, `GET /api/markets/prices`
- **Added:**
  - `GET /api/farmer/dashboard`
  - `POST /api/markets/net-realization`
  - `POST /api/markets/compare`
  - `POST /api/markets/ai-advice`
  - `POST /api/produce`, `GET /api/produce`
  - `POST /api/buyers/profile`, `GET /api/buyers/profile/me`, `GET /api/buyers/demands`, `POST /api/buyers/demands`
  - `POST /api/orders/requests`, `GET /api/orders/requests`, `POST /api/orders/requests/{id}/offers`, `GET /api/orders/requests/{id}/offers`, `POST /api/orders/offers/{id}/accept`, `POST /api/orders/offers/{id}/reject`, `GET /api/orders`, `PATCH /api/orders/{id}/delivery`, `PATCH /api/orders/{id}/payment`
  - `GET /api/admin/verifications`, `PATCH /api/admin/buyers/{id}/verify`, `GET /api/admin/monitoring`

---

## 7. Gemini Integration Changes

- Added `backend/app/services/market_advisor_service.py` using the backend-only `GEMINI_API_KEY` and `GEMINI_MODEL` (`gemini-3.5-flash-lite`).
- Sends only deterministic `MarketComparison` calculations and 2 RAG chunks; returns structured explanations in `te`/`hi`/`en` with an explicit non-guarantee disclaimer and deterministic fallback.

---

## 8. Tests & Build Results

- **Backend (`python tests/test_api.py`):** Ran 19 tests; **18 passed, 1 skipped** (`test_07_live_gemini_integration` skipped because `GEMINI_API_KEY` is not set in this environment). Covers auth/RBAC, rate limiting, net realization math, market comparison ranking, Telugu AI advisor fallback, buyer verification enforcement, and full E2E request → offer → order → delivery → payment persistence.
- **Frontend (`npm test`):** **5/5 Vitest + `axe-core` accessibility tests passed** across all existing and new MANDISETU pages (`MarketComparison`, `BuyerMarketplace`, `OrdersTransactions`, `AdminVerification`, `Landing`, `Dashboard`, `MandiPrices`, `Profile`, `Settings`, etc.).
- **Lint (`npm run lint`):** Passed with **0 errors, 0 warnings**.
- **Production Build (`npm run build`):** `tsc -b && vite build` succeeded cleanly.

---

## 9. Known Limitations & Unverified External Integrations

- **Unverified Live Gemini API:** `GEMINI_API_KEY` is not configured in this environment, so live Gemini responses for `/api/markets/ai-advice` are unverified (deterministic fallback was verified).
- **Unverified Live AGMARKNET API:** `AGMARKNET_API_KEY` is not configured (`MARKET_MODE=unavailable`), so live `data.gov.in` responses and upstream `grade`/`variety` population remain unverified.
- **Unverified Sarvam AI Telugu TTS:** `SARVAM_API_KEY` is not configured; browser Web Speech fallback is used.
- **Geographical Focus:** Retained Bihar districts/state per Rule 9 ("Do not change the project's geographical focus without checking the approved requirements").
- **Screenshots:** Not captured in this headless CLI environment.

---

## 10. P0 Status & Recommended Next Steps for P1

- **P0 Status:** All approved P0 roadmap items (Stages 1–3) are implemented and tested.
- **Next Steps (Pending Explicit Approval):**
  1. Confirm target state/districts if shifting from Bihar to Telangana/Andhra Pradesh or multi-state.
  2. Proceed to **P1**: FPO Management, Member Onboarding, Grade/Quantity Lot Aggregation, Bulk Selling, and Deterministic Proceeds Distribution (`fpo.py`, `fpo_service.py`, `FpoHub.tsx`), plus market-specific RAG chunks.
