# MANDISETU — Repository Audit & Problem Statement Alignment Report

**Repository Audited:** `https://github.com/abhhe/agritech` (Existing Application: **Kisan Saathi AI / AgriTech Bihar**)  
**Target Platform:** **MANDISETU — AI-Powered Agricultural Market Intelligence Platform**  
**Audit Date:** December 8, 2026  
**Audit Scope:** Read-only inspection of source code, schemas, API routes, services, frontend pages, tests, and deployment configuration. No code, database tables, or files were modified or deleted.

---

## 1. Executive Summary

The existing repository (`abhhe/agritech`) is a well-structured, full-stack agricultural assistant (**Kisan Saathi AI**) built with **FastAPI + SQLAlchemy (SQLite/PostgreSQL)** on the backend and **React 19 + TypeScript + Vite + Tailwind CSS v4 + IndexedDB** on the frontend. It includes working authentication, persistent rate limiting, offline-first PWA caching, a pure-Python TF-IDF RAG pipeline, Google Gemini REST integration with honest fallback handling, live Open-Meteo/MET Norway weather integration, and a foundational AGMARKNET (`data.gov.in`) mandi price integration.

However, the current product is **agronomy-centric and Bihar-specific** (crop disease diagnosis, irrigation/sowing advice, knowledge articles, government schemes, Bhojpuri/Maithili translations), whereas **MANDISETU** is a **market-intelligence, net-realization, FPO collective-selling, and verified-buyer transaction platform** requiring **Telugu, Hindi, and English** support.

### Key Findings
- **Strong Reusable Core:** Authentication (`auth.py`, `security.py`), FastAPI app scaffolding (`main.py`, `config.py`, `session.py`), Gemini REST client pattern (`ai_service.py`), AGMARKNET fetcher + `CachedMarketRecord` (`market_service.py`), offline IndexedDB/PWA shell (`db.ts`, `sw.js`), and accessible mobile-first UI layout (`Layout.tsx`).
- **Critical Gaps:** Zero support for **Net Realization calculation**, **Market Comparison**, **FPO management & produce aggregation**, **Verified Buyer marketplace & admin approval**, **Offers/Negotiations/Orders/Transactions**, **Role-Based Access Control (RBAC)**, and **Telugu (`te`)** localization.
- **Data & Geography Mismatch:** Hardcoded to **Bihar** (12 districts, Bihar soil types, `bho`/`mai` languages). Target state/districts for MANDISETU (e.g., Telangana/Andhra Pradesh given Telugu requirement, or multi-state) must be confirmed before refactoring.

---

## 2. Existing Project Overview

| Attribute | Observed Value (Source-Verified) |
|---|---|
| **App Name** | `Kisan Saathi AI` (`backend/app/core/config.py`, `.env.example`) |
| **Frontend Package Name** | `agritech-bihar-frontend` (`frontend/package.json`) |
| **Target Geography** | Bihar — 12 districts (`Patna`, `Muzaffarpur`, `Rohtas`, `Purnia`, `Gaya`, `Darbhanga`, `Bhagalpur`, `West Champaran`, `East Champaran`, `Katihar`, `Nalanda`, `Begusarai`) |
| **Primary Persona** | Individual smallholder farmer (no buyer, FPO, or admin roles) |
| **Core Workflows** | AI Farming Chat, Crop Disease Photo Diagnosis, 6-card Agronomy Recommendations, Live Weather, Mandi Price Lookup, Govt Schemes, Knowledge Base |
| **Deployment** | Render-ready (`CORS_ORIGIN_REGEX` for `*.onrender.com`, `frontend/.env.production` pointing to `https://agritech-zwcs.onrender.com/api`, `frontend/public/_redirects`) |

---

## 3. Complete Technology Stack

### Backend (`backend/requirements.txt`)
- **Framework:** FastAPI (`>=0.115.0`) + Uvicorn (`>=0.32.0`)
- **Validation & Settings:** Pydantic (`>=2.10.0`), `pydantic-settings` (`>=2.6.0`), `python-dotenv` (`>=1.0.1`)
- **Database & ORM:** SQLAlchemy (`>=2.0.36`), SQLite default (`sqlite:///./kisan_saathi.db`), PostgreSQL-compatible
- **HTTP Client:** `httpx` (`>=0.28.0`) for Gemini, AGMARKNET, Open-Meteo, MET Norway, and Sarvam AI
- **File Uploads:** `python-multipart` (`>=0.0.18`)
- **Testing:** Python `unittest` + FastAPI `TestClient` (`tests/test_api.py`)

### Frontend (`frontend/package.json`)
- **UI Library:** React 19 (`^19.0.0`), React Router DOM (`^7.1.1`), Lucide React (`^0.468.0`)
- **Build & Styling:** Vite (`^6.0.5`), TypeScript (`~5.7.2`), Tailwind CSS v4 (`@tailwindcss/vite ^4.0.0`)
- **Offline Storage:** `idb` (`^8.0.1`) + custom Service Worker (`frontend/public/sw.js`)
- **Testing & Quality:** Vitest (`^5.1.2`), React Testing Library (`^16.3.3`), `axe-core` (`^4.14.1`), ESLint (`^10.16.0`)

### CI/CD (`.github/workflows/ci.yml`)
- GitHub Actions running `python tests/test_api.py` (Python 3.12) and `npm run lint`, `npm test`, `npm run build` (Node 22).

---

## 4. Existing Module Inventory

### Backend Modules
- **API Routers (`backend/app/api/`):** `health.py`, `auth.py`, `farmer.py`, `assistant.py`, `diagnosis.py`, `recommendations.py`, `weather.py`, `markets.py`, `schemes.py`, `knowledge.py`
- **Services (`backend/app/services/`):** `ai_service.py`, `rag_service.py`, `diagnosis_service.py`, `recommendation_service.py`, `weather_service.py`, `market_service.py`, `scheme_service.py`, `knowledge_service.py`, `voice_service.py`
- **Core & DB (`backend/app/core/`, `backend/app/database/`, `backend/app/models/`):** `config.py`, `security.py`, `session.py`, `entities.py`

### Frontend Modules
- **Pages (`frontend/src/pages/`):** `Landing.tsx`, `Dashboard.tsx`, `Assistant.tsx`, `Diagnosis.tsx`, `Recommendations.tsx`, `Weather.tsx`, `MandiPrices.tsx`, `Schemes.tsx`, `Knowledge.tsx`, `Profile.tsx`, `Settings.tsx`
- **State & Services (`frontend/src/`):** `context/AppContext.tsx`, `context/useApp.ts`, `services/api.ts`, `services/db.ts`, `components/Layout.tsx`, `components/FormattedText.tsx`, `constants/bihar.ts`
- **Translations (`frontend/src/translations/`):** `index.ts`, `en.ts`, `hi.ts`, `bho.ts`, `mai.ts`

---

## 5. Detailed Source-Code Evidence for Existing Features

| Feature | File Path(s) | Symbol(s) / Endpoint(s) | DB Table(s) | Implementation Status |
|---|---|---|---|---|
| **Auth & Sessions** | `backend/app/api/auth.py`, `backend/app/core/security.py` | `register`, `login`, `logout`, `get_optional_user`, `hash_password`, `create_session_token` (`/api/auth/*`) | `users`, `farmer_profiles`, `revoked_tokens` | **Fully Implemented** (PBKDF2-HMAC-SHA256 + HMAC-SHA256 bearer tokens; no RBAC roles yet) |
| **Rate Limiting** | `backend/app/core/security.py`, `backend/app/main.py` | `check_rate_limit` (global FastAPI dependency) | `rate_limit_records` | **Fully Implemented** (60s sliding window per IP) |
| **Farmer Profile & Preferences** | `backend/app/api/farmer.py`, `frontend/src/pages/Profile.tsx`, `Settings.tsx` | `get_profile`, `update_profile`, `get_preferences`, `update_preferences` (`/api/farmer/*`) | `farmer_profiles`, `farms`, `user_preferences` | **Fully Implemented** (supports both authenticated users and guest `client_id`) |
| **Market Prices (AGMARKNET)** | `backend/app/api/markets.py`, `backend/app/services/market_service.py`, `frontend/src/pages/MandiPrices.tsx` | `list_market_metadata`, `get_market_prices`, `fetch_market_prices` (`/api/markets`, `/api/markets/prices`) | `cached_market_records` | **Partially Implemented** (Live `data.gov.in` fetch works when key is set; defaults to `MARKET_MODE=unavailable`; `include_sample=True` shows 4 Bihar demo rows; no grade/quantity comparison; DB cache is written but not read as fallback) |
| **AI Selling Guidance** | `backend/app/api/markets.py`, `backend/app/services/ai_service.py` | `get_market_selling_guidance` (`/api/markets/selling-guidance`) | None | **Partially Implemented** (Calls `generate_assistant_reply` with a static Bihar PACS/FPO prompt; does NOT receive live prices or net realization data) |
| **AI Chat + RAG** | `backend/app/api/assistant.py`, `backend/app/services/ai_service.py`, `rag_service.py`, `frontend/src/pages/Assistant.tsx` | `chat`, `generate_assistant_reply`, `retrieve_context` (`/api/assistant/*`) | `conversations`, `messages` | **Fully Implemented** (Gemini REST + TF-IDF RAG over `BIHAR_KNOWLEDGE_BASE` + weather tool + honest fallback) |
| **Voice STT/TTS** | `backend/app/services/voice_service.py`, `frontend/src/pages/Assistant.tsx` | `synthesize_speech`, `get_voice_capabilities` (`/api/assistant/voice/tts`) | None | **Partially Implemented** (Sarvam AI TTS for `hi`/`en` + browser Web Speech fallback; no Telugu) |
| **Crop Disease Diagnosis** | `backend/app/api/diagnosis.py`, `diagnosis_service.py`, `frontend/src/pages/Diagnosis.tsx` | `analyze_crop`, `analyze_crop_diagnosis` (`/api/diagnosis/*`) | `crop_diagnoses` | **Fully Implemented** (Gemini multimodal vision + magic-byte validation + fallback) |
| **Smart Recommendations** | `backend/app/api/recommendations.py`, `recommendation_service.py`, `frontend/src/pages/Recommendations.tsx` | `generate_recommendations`, `generate_smart_recommendations` (`/api/recommendations/*`) | `recommendations` | **Fully Implemented** (Rule-based agronomy cards using Open-Meteo weather) |
| **Weather** | `backend/app/api/weather.py`, `weather_service.py`, `frontend/src/pages/Weather.tsx` | `fetch_weather`, `get_weather_for_district` (`/api/weather/*`) | None (30-min in-memory cache) | **Fully Implemented** (Open-Meteo + MET Norway fallback for 12 Bihar districts) |
| **Schemes & Knowledge** | `backend/app/api/schemes.py`, `knowledge.py`, `scheme_service.py`, `knowledge_service.py` | `list_schemes`, `list_articles`, `save_article` (`/api/schemes/*`, `/api/knowledge/*`) | `saved_articles` | **Fully Implemented** (Static curated Bihar/India datasets) |
| **Offline & PWA** | `frontend/src/services/db.ts`, `frontend/public/sw.js`, `manifest.json` | `savePreferences`, `cacheMarket`, `enqueueSync` | IndexedDB (`kisan-saathi-ai-db`) | **Fully Implemented** (Caches preferences, weather, markets, knowledge, drafts, and offline sync queue) |
| **Multilingual UI** | `frontend/src/translations/` | `en.ts`, `hi.ts`, `bho.ts`, `mai.ts` | `user_preferences` | **Fully Implemented for `en`/`hi`**; partial `bho`/`mai`; **no `te` (Telugu)** |

---

## 6. PS 2 Requirement Mapping (Feature-by-Feature Comparison)

**Categories:**
- **CATEGORY 1 — KEEP AND REUSE**
- **CATEGORY 2 — MODIFY AND EXTEND**
- **CATEGORY 3 — NEW DEVELOPMENT REQUIRED**
- **CATEGORY 4 — NOT REQUIRED FOR THE CORE HACKATHON SCOPE**
- **CATEGORY 5 — REVIEW BEFORE DECIDING**

| Feature | Existing File(s) | Current Implementation Status | PS 2 Requirement | Category | Required Changes |
|---|---|---|---|---|---|
| **Auth, Password Hashing & Token Revocation** | `backend/app/api/auth.py`, `backend/app/core/security.py` | Implemented (single user type) | Multi-role access (Farmer, FPO Admin, Buyer, Platform Admin) | **CATEGORY 2 — MODIFY AND EXTEND** | Add `role` column to `users`, role-checking dependencies (`require_role`), and buyer/FPO registration flows. |
| **Rate Limiting & Health/Status** | `backend/app/core/security.py`, `backend/app/api/health.py` | Implemented | System reliability & status monitoring | **CATEGORY 1 — KEEP AND REUSE** | Update app name to `MANDISETU` in `config.py`. |
| **Offline PWA & IndexedDB Sync** | `frontend/src/services/db.ts`, `frontend/public/sw.js`, `manifest.json` | Implemented | Mobile-friendly, resilient farmer UX | **CATEGORY 1 — KEEP AND REUSE** | Rename cache/DB keys to `mandisetu` (optional); extend sync queue for selling requests if needed. |
| **Farmer Profile** | `backend/app/api/farmer.py`, `frontend/src/pages/Profile.tsx` | Implemented (Bihar-specific) | Farmer onboarding & regional context | **CATEGORY 2 — MODIFY AND EXTEND** | Parameterize state/districts (remove hardcoded Bihar), add FPO membership status & produce summary. |
| **Market Price Intelligence** | `backend/app/api/markets.py`, `market_service.py`, `frontend/src/pages/MandiPrices.tsx` | Partially implemented (no grade, no quantity, no DB cache fallback) | Req A: Commodity prices across markets with location, grade, quantity, source & live/sample distinction | **CATEGORY 2 — MODIFY AND EXTEND** | Add `grade` & `variety` fields, state/district/market metadata API, DB cache fallback for recent verified records, and clear Live vs. Sample badges. |
| **AI-Powered Selling Recommendations** | `backend/app/api/markets.py`, `ai_service.py` | Partially implemented (generic prompt, ungrounded in prices) | Req B: Gemini explains recommended markets/options without inventing prices | **CATEGORY 2 — MODIFY AND EXTEND** | Feed deterministic backend comparison & net realization outputs into Gemini prompt; enforce disclaimer that estimates are not guaranteed. |
| **Multilingual & Voice Accessibility** | `frontend/src/translations/*`, `voice_service.py`, `Settings.tsx` | Implemented for `en`/`hi`, partial `bho`/`mai` | Req G: **Telugu, Hindi, English** + voice | **CATEGORY 2 — MODIFY AND EXTEND** | Add `te.ts` (Telugu), update `voice_service.py` (`te-IN`, `hi-IN`, `en-IN`), update `ai_service.py` language instructions. |
| **Net Realization Calculator** | *None* | Missing | Req C: Deterministic gross value, transport, handling, market fees, net realization & per-unit return | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | Build deterministic `net_realization_service.py`, `/api/markets/net-realization` & `/api/markets/compare`, plus frontend calculator & comparison UI. |
| **Market Comparison Engine** | *None* | Missing | Req A & C: Side-by-side comparison across mandis, FPOs, and verified buyers | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | Build multi-option comparison endpoint ranking by net realization (not just modal price). |
| **FPO Management & Collective Selling** | *None* | Missing | Req D: FPO registration, farmer membership, produce registration, grade/qty aggregation, bulk lots, proceeds distribution | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | New DB tables, `/api/fpo/*` endpoints, FPO dashboard, aggregation & proceeds split calculator. |
| **Verified Buyer Connectivity & Marketplace** | *None* | Missing | Req E: Buyer registration, profiles, admin verification workflow, demand listings, farmer-buyer connection | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | New DB tables, `/api/buyers/*` & `/api/admin/buyers/*` endpoints, strict `verification_status` (`pending`/`verified`/`rejected`), never mark demo buyers as verified. |
| **Offers, Orders & Transaction Tracking** | *None* | Missing | Req F: Selling requests, buyer offers, accept/reject, order confirmation, dispatch, delivery, payment status, history | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | New DB tables, `/api/selling-requests/*`, `/api/offers/*`, `/api/orders/*`, `/api/transactions/*`, state-machine validation, and tracking UI. |
| **Admin Verification Dashboard** | *None* | Missing | Req E: Admin approval workflow for buyers & FPOs | **CATEGORY 3 — NEW DEVELOPMENT REQUIRED** | Admin-only routes and UI queue for reviewing buyer/FPO documents and approving/rejecting. |
| **Crop Disease Diagnosis** | `diagnosis.py`, `diagnosis_service.py`, `Diagnosis.tsx` | Implemented | Outside core market-selling workflow | **CATEGORY 4 — NOT REQUIRED FOR THE CORE HACKATHON SCOPE** | Hide from main MANDISETU navigation; retain backend/code intact. |
| **Knowledge Articles** | `knowledge.py`, `knowledge_service.py`, `Knowledge.tsx` | Implemented | Outside core market-selling workflow | **CATEGORY 4 — NOT REQUIRED FOR THE CORE HACKATHON SCOPE** | Hide from main navigation; optionally repurpose RAG chunks for grading/post-harvest storage tips. |
| **Agronomic Recommendations** | `recommendations.py`, `recommendation_service.py`, `Recommendations.tsx` | Implemented | Outside core market-selling workflow | **CATEGORY 4 — NOT REQUIRED FOR THE CORE HACKATHON SCOPE** | Hide from main navigation; keep code intact. |
| **General Farming AI Chat** | `assistant.py`, `ai_service.py`, `Assistant.tsx` | Implemented | Can be refocused as AI Market Advisor | **CATEGORY 5 — REVIEW BEFORE DECIDING** | Either repurpose `/assistant` into the **Gemini AI Market Advisor** or keep general chat secondary and add a dedicated Market Advisor panel. |
| **Weather & Irrigation** | `weather.py`, `weather_service.py`, `Weather.tsx` | Implemented | Harvest/transport/spoilage risk context | **CATEGORY 5 — REVIEW BEFORE DECIDING** | Remove standalone Weather tab from primary nav; optionally surface rain/spoilage alerts inside Market Comparison / Dispatch. |
| **Government Schemes** | `schemes.py`, `scheme_service.py`, `Schemes.tsx` | Implemented | MSP/e-NAM/FPO scheme awareness | **CATEGORY 5 — REVIEW BEFORE DECIDING** | Keep as secondary/footer link or filter only to marketing/FPO schemes (e-NAM, PM-AASHA, FPO Equity Grant). |

---

## 7. Features Outside the Core Product (Simplification Strategy)

Per **Part 4** rules, **no existing files or database tables should be deleted**. Instead, to keep MANDISETU focused on the farmer-to-market selling journey:
1. **Remove from Primary Navigation (`Layout.tsx`):** `Diagnosis` (`/diagnosis`), `Recommendations` (`/recommendations`), `Knowledge` (`/knowledge`), and standalone `Weather` (`/weather`) / `Schemes` (`/schemes`) links.
2. **Retain Backend Routes & Shared Services:** Keep all existing FastAPI routers mounted and tests passing, while repurposing:
   - `ai_service.py` + `rag_service.py` → add market/grading/FPO/e-NAM knowledge chunks and market-advisor prompts.
   - `weather_service.py` → optional spoilage/transit-rain warning widget during harvest/dispatch.
   - `FormattedText.tsx`, `db.ts`, `security.py` → reused directly across all new MANDISETU pages.

---

## 8. Existing Database Analysis & Proposed Schema

### 8.1 Existing Tables (`backend/app/models/entities.py`)

| Table | Stores | Used By | Supports MANDISETU? | Required Changes |
|---|---|---|---|---|
| `users` | `id`, `username`, `password_hash`, `created_at` | `auth.py` | Partially | Add `role` (`farmer`, `fpo_admin`, `buyer`, `admin`), `phone`, `is_active`. |
| `farmer_profiles` | `client_id`, `user_id`, `name`, `preferred_language`, `village`, `district`, `primary_crop`, `crops_grown`, `consent_given` | `auth.py`, `farmer.py` | Yes | Add `state` field; support `te` in `preferred_language`. |
| `farms` | `profile_id`, `district`, `village`, `land_area_acres`, `soil_type`, `irrigation_available` | `farmer.py` | Optional | Keep intact for backward compatibility. |
| `crops` | `farm_id`, `crop_name`, `variety`, `sowing_date`, `growth_stage` | `entities.py` (linked to `farms`) | Optional | Keep intact. |
| `cached_market_records` | `state`, `district`, `market_name`, `commodity`, `min_price`, `max_price`, `modal_price`, `unit`, `price_date`, `source`, `is_sample`, `fetched_at` | `market_service.py` | Partially | Add `variety`, `grade`, `market_id` (FK to `markets`). |
| `conversations`, `messages` | Chat sessions & messages | `assistant.py` | Yes | Reuse for AI Market Advisor conversations. |
| `user_preferences` | `client_id`, `language`, `offline_sync_enabled`, `voice_enabled` | `farmer.py` | Yes | Reuse as-is (`language` supports `te`, `hi`, `en`). |
| `rate_limit_records`, `revoked_tokens` | Security state | `security.py` | Yes | Reuse as-is. |
| `farming_sessions`, `crop_diagnoses`, `recommendations`, `saved_articles` | Legacy agronomy modules | `diagnosis.py`, `recommendations.py`, `knowledge.py` | No (legacy) | Keep untouched; do not drop. |

### 8.2 Proposed New Tables for MANDISETU

1. **`markets`**: `id`, `name`, `state`, `district`, `market_type` (`APMC`, `Rythu Bazaar`, `Private`, `FPO Hub`), `latitude`, `longitude`, `mandi_fee_pct`, `handling_charge_per_qtl`, `is_active`.
2. **`market_prices`** (or extended `cached_market_records`): `id`, `market_id` (FK), `commodity`, `variety`, `grade` (`FAQ`, `Grade A`, `Grade B`), `min_price`, `max_price`, `modal_price`, `unit`, `price_date`, `source`, `is_sample`, `fetched_at`.
3. **`transport_cost_rules`**: `id`, `origin_district`, `market_id` (FK), `distance_km`, `cost_per_km_per_qtl`, `base_loading_cost`, `estimated_hours`.
4. **`market_comparisons`**: `id`, `client_id`, `commodity`, `grade`, `quantity_qtl`, `origin_district`, `inputs_json`, `results_json`, `best_option_label`, `created_at`.
5. **`ai_market_insights`**: `id`, `comparison_id` (FK, nullable), `client_id`, `commodity`, `district`, `language`, `prompt_context_hash`, `insight_text`, `provider`, `is_fallback`, `disclaimer`, `created_at`.
6. **`fpos`**: `id`, `name`, `registration_number`, `state`, `district`, `admin_user_id` (FK -> `users`), `commission_pct`, `is_verified`, `created_at`.
7. **`fpo_members`**: `id`, `fpo_id` (FK), `farmer_profile_id` (FK), `role` (`member`, `lead`), `status` (`active`, `pending`), `joined_at`.
8. **`aggregated_lots`**: `id`, `fpo_id` (FK), `commodity`, `grade`, `total_quantity_qtl`, `target_price_per_qtl`, `status` (`collecting`, `open_for_bids`, `sold`, `settled`), `created_at`.
9. **`produce_listings`** (Farmer individual produce or FPO lot contribution): `id`, `farmer_profile_id` (FK), `aggregated_lot_id` (FK, nullable), `commodity`, `variety`, `grade`, `quantity_qtl`, `expected_price_per_qtl`, `harvest_date`, `district`, `status` (`draft`, `listed`, `pooled`, `in_negotiation`, `sold`), `created_at`.
10. **`buyer_profiles`**: `id`, `user_id` (FK -> `users`), `business_name`, `buyer_type` (`Wholesaler`, `Processor`, `Exporter`, `Retail Chain`), `gst_or_license_no`, `state`, `district`, `verification_status` (`pending`, `verified`, `rejected`), `is_demo`, `verified_by_admin_id` (FK, nullable), `verified_at`, `created_at`.
11. **`buyer_demands`**: `id`, `buyer_id` (FK -> `buyer_profiles`), `commodity`, `grade`, `required_quantity_qtl`, `offered_price_per_qtl`, `delivery_location`, `valid_until`, `status` (`open`, `fulfilled`, `closed`), `created_at`.
12. **`selling_requests`**: `id`, `seller_type` (`farmer`, `fpo`), `farmer_profile_id` (FK, nullable), `aggregated_lot_id` (FK, nullable), `produce_listing_id` (FK, nullable), `target_buyer_id` (FK, nullable), `commodity`, `grade`, `quantity_qtl`, `asking_price_per_qtl`, `status` (`open`, `offer_received`, `accepted`, `cancelled`), `created_at`.
13. **`buyer_offers`**: `id`, `selling_request_id` (FK), `buyer_id` (FK), `offered_price_per_qtl`, `quantity_qtl`, `transport_borne_by` (`buyer`, `seller`), `notes`, `status` (`pending`, `accepted`, `rejected`, `withdrawn`), `created_at`.
14. **`selling_orders`**: `id`, `order_number`, `selling_request_id` (FK), `accepted_offer_id` (FK), `buyer_id` (FK), `seller_type`, `farmer_profile_id` (FK, nullable), `aggregated_lot_id` (FK, nullable), `agreed_price_per_qtl`, `quantity_qtl`, `gross_amount`, `deductions_amount`, `net_payable`, `order_status` (`confirmed`, `dispatched`, `in_transit`, `delivered`, `completed`, `disputed`), `created_at`.
15. **`delivery_tracking`**: `id`, `order_id` (FK), `status`, `vehicle_no`, `driver_contact`, `remarks`, `updated_at`.
16. **`transactions` & `fpo_proceeds_distributions`**:
    - `transactions`: `id`, `order_id` (FK), `payer_buyer_id` (FK), `amount`, `payment_method`, `payment_status` (`pending`, `escrow`, `paid`, `failed`), `reference_no`, `paid_at`.
    - `fpo_proceeds_distributions`: `id`, `order_id` (FK), `aggregated_lot_id` (FK), `farmer_profile_id` (FK), `contributed_qty_qtl`, `share_pct`, `gross_share`, `fpo_commission`, `net_payout`, `payout_status` (`pending`, `paid`).

### 8.3 Proposed ER Diagram (Core MANDISETU Entities)

```mermaid
erDiagram
    USERS ||--o| FARMER_PROFILES : has
    USERS ||--o| BUYER_PROFILES : owns
    USERS ||--o{ FPOS : administers
    FPOS ||--o{ FPO_MEMBERS : has
    FARMER_PROFILES ||--o{ FPO_MEMBERS : joins
    FPOS ||--o{ AGGREGATED_LOTS : pools
    FARMER_PROFILES ||--o{ PRODUCE_LISTINGS : lists
    AGGREGATED_LOTS ||--o{ PRODUCE_LISTINGS : aggregates
    BUYER_PROFILES ||--o{ BUYER_DEMANDS : posts
    SELLING_REQUESTS ||--o{ BUYER_OFFERS : receives
    BUYER_PROFILES ||--o{ BUYER_OFFERS : submits
    SELLING_REQUESTS ||--o| SELLING_ORDERS : converts_to
    BUYER_OFFERS ||--o| SELLING_ORDERS : accepted_as
    SELLING_ORDERS ||--o{ DELIVERY_TRACKING : tracks
    SELLING_ORDERS ||--o{ TRANSACTIONS : settles
    SELLING_ORDERS ||--o{ FPO_PROCEEDS_DISTRIBUTIONS : distributes
```

---

## 9. Audit of Existing AI & External Integrations

### 9.1 Google Gemini Integration (`backend/app/services/ai_service.py`)
- **Initialization & Transport:** Direct `httpx.AsyncClient` POST to `https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent` with `x-goog-api-key` header.
- **Model:** `gemini-3.5-flash-lite` (configurable via `GEMINI_MODEL` in `.env`).
- **Timeouts & Retries:** `AI_TIMEOUT_SECONDS=20.0`, `AI_MAX_RETRIES=2` with `0.5s` backoff.
- **RAG (`rag_service.py`):** Pure-Python TF-IDF cosine similarity over 10 static `BIHAR_KNOWLEDGE_BASE` chunks with `RAG_MIN_SCORE=0.12`. Currently **zero market-intelligence chunks** (no mandi fees, grading standards, FPO rules, or e-NAM workflows).
- **Error Handling & Grounding:** Handles HTTP 400/401/403/404 and timeouts cleanly, returning `is_fallback=True` with an honest notice. However, `/api/markets/selling-guidance` in `markets.py` does **not** inject any actual market prices or net realization calculations into the prompt.
- **Recommendation for MANDISETU:** Keep the `httpx` Gemini client and fallback pattern, but build a dedicated `market_advisor_service.py` that receives **pre-computed deterministic JSON** from `net_realization_service.py` and instructs Gemini to *only explain and compare those verified numbers* in `te`/`hi`/`en` with an explicit non-guarantee disclaimer.

### 9.2 AGMARKNET / `data.gov.in` Integration (`backend/app/services/market_service.py`)
- **Endpoint:** `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`
- **Configuration:** Controlled by `MARKET_MODE` (defaults to `"unavailable"`) and `AGMARKNET_API_KEY` (empty by default).
- **Supported Filters:** `state`, `district`, `commodity` via `filters[...]` query params (`limit=30`), plus post-fetch `market` substring filter.
- **Missing Fields:** Does **not** extract `variety` or `grade` from AGMARKNET records (even though `data.gov.in` resource `9ef84268-d588-465a-a308-a864a43d0070` typically includes `variety` and `grade` fields — *unverified against live API without a key*).
- **Data Integrity:** Properly separates `is_sample=True` (`SAMPLE_DEMO_PRICES`) from live records and only returns sample data when `include_sample=True`.
- **Gap:** Writes live records to `CachedMarketRecord`, but `fetch_market_prices` never reads from `CachedMarketRecord` when the external API is unreachable or rate-limited.

---

## 10. Proposed MANDISETU Application Architecture

### Architecture Principles
1. **Deterministic Financial Core:** All gross value, transport, handling, mandi fee, and net realization math runs in Python (`net_realization_service.py`), never in Gemini.
2. **Strict Data Provenance:** Every price, buyer, and insight carries explicit metadata (`is_sample`, `verification_status`, `is_fallback`, `source`, `price_date`).
3. **Role-Aware Access:** Extend `User` with `role` (`farmer`, `fpo_admin`, `buyer`, `admin`) while preserving guest-mode browsing for public market prices.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph Frontend ["Frontend (React 19 + Vite + Tailwind + PWA/IDB)"]
        UI["Farmer / FPO / Buyer / Admin UI (te / hi / en)"]
        Voice["Web Speech / Sarvam Voice"]
        IDB["IndexedDB Offline Cache"]
    end

    subgraph Backend ["Backend (FastAPI + SQLAlchemy)"]
        Auth["Auth & RBAC (/api/auth)"]
        MarketAPI["Market Intelligence & Comparison (/api/markets)"]
        NetCalc["Deterministic Net Realization Engine"]
        FPOAPI["FPO & Collective Selling (/api/fpo)"]
        BuyerAPI["Buyer Marketplace & Admin Verify (/api/buyers, /api/admin)"]
        OrderAPI["Requests, Offers, Orders & Txns (/api/orders, /api/transactions)"]
        AIAdvisor["Gemini Market Advisor Service"]
    end

    subgraph External ["External APIs & DB"]
        DB[(SQLite / PostgreSQL)]
        AGMARKNET["AGMARKNET (data.gov.in)"]
        Gemini["Google Gemini API"]
    end

    UI --> Auth & MarketAPI & FPOAPI & BuyerAPI & OrderAPI
    UI <--> Voice
    UI <--> IDB
    MarketAPI --> NetCalc
    MarketAPI --> AGMARKNET
    MarketAPI --> AIAdvisor
    AIAdvisor --> Gemini
    Auth & MarketAPI & FPOAPI & BuyerAPI & OrderAPI --> DB
```

### Proposed End-to-End Farmer Selling Workflow

```mermaid
flowchart LR
    A["1. Select Commodity, Grade & Qty"] --> B["2. View Live/Sample Mandi Prices"]
    B --> C["3. Run Net Realization & Market Comparison"]
    C --> D["4. Read Gemini AI Explanation (te/hi/en)"]
    D --> E{"5. Choose Selling Channel"}
    E -->|Individual| F1["Create Selling Request / Browse Verified Buyers"]
    E -->|Collective| F2["Pool Produce into FPO Aggregated Lot"]
    F1 & F2 --> G["6. Receive & Accept Buyer Offer"]
    G --> H["7. Order Confirmed -> Dispatch -> Delivery -> Payment"]
    F2 --> I["8. FPO Distributes Proceeds to Farmers"]
```

### Frontend & Backend Mapping
- **Reuse:** `Landing.tsx` (rebrand to MANDISETU), `Profile.tsx` (extend for roles/FPO), `Settings.tsx` (add Telugu + voice), `MandiPrices.tsx` (extend with grade/source badges), `Layout.tsx` (update nav to MANDISETU modules).
- **New Frontend Pages:** `MarketComparison.tsx` (includes Net Realization Calculator + Gemini Market Advisor), `FpoHub.tsx` (FPO management & collective lot pooling), `BuyerMarketplace.tsx` (verified buyer demands & selling requests), `OrdersTransactions.tsx` (offers, order tracking, payment status), `AdminVerification.tsx` (buyer/FPO approval queue).
- **New Backend Routers:** `fpo.py`, `buyers.py`, `orders.py`, `admin.py`, plus extensions to `markets.py` and `auth.py`.

---

## 11. Complete Development Roadmap (P0 / P1 / P2)

### P0 — Essential for Hackathon Demonstration
1. **P0.1 Regional & Language Foundation (`te`, `hi`, `en`):**
   - *Work:* Replace Bihar-only constants with configurable target state/districts; add `frontend/src/translations/te.ts`; update `voice_service.py` and `ai_service.py` for Telugu; rebrand to MANDISETU.
   - *Files:* `frontend/src/translations/te.ts` (new), `index.ts`, `Layout.tsx`, `backend/app/core/config.py`, `voice_service.py`.
2. **P0.2 RBAC & Multi-Role Auth:**
   - *Work:* Add `role` to `User`, role-based dependencies, and buyer/FPO registration endpoints.
   - *Files:* `backend/app/models/entities.py`, `backend/app/api/auth.py`, `backend/app/schemas/farmer.py`.
3. **P0.3 Enhanced Market Intelligence & Deterministic Net Realization Engine:**
   - *Work:* Add `markets`, `market_prices` (with `grade`, `variety`), `transport_cost_rules`; build `net_realization_service.py` (gross value, transport, handling, mandi fees, net realization, net per unit) and `/api/markets/compare`; add DB cache fallback to `market_service.py`.
   - *Files:* `backend/app/services/net_realization_service.py` (new), `market_service.py`, `backend/app/api/markets.py`, `frontend/src/pages/MarketComparison.tsx` (new), `MandiPrices.tsx`.
4. **P0.4 Grounded Gemini AI Market Advisor:**
   - *Work:* Pass deterministic comparison & net realization results into Gemini to generate farmer-friendly explanations in `te`/`hi`/`en` with non-guarantee disclaimers.
   - *Files:* `backend/app/services/market_advisor_service.py` (new), `backend/app/api/markets.py`.
5. **P0.5 Verified Buyer Connectivity & Admin Approval:**
   - *Work:* Buyer profiles, `verification_status` (`pending`/`verified`/`rejected`), buyer demand listings, and admin approval endpoint/UI. Ensure demo buyers are explicitly flagged `is_demo=True` and never labeled genuinely verified.
   - *Files:* `backend/app/api/buyers.py` (new), `admin.py` (new), `frontend/src/pages/BuyerMarketplace.tsx` (new), `AdminVerification.tsx` (new).
6. **P0.6 End-to-End Selling Request → Offer → Order → Transaction Flow:**
   - *Work:* Create selling request, buyer offer submission, accept/reject, order confirmation, dispatch/delivery status updates, payment status, and transaction history.
   - *Files:* `backend/app/api/orders.py` (new), `frontend/src/pages/OrdersTransactions.tsx` (new).

### P1 — Important Supporting Functionality
7. **P1.1 FPO Management & Collective Selling:**
   - *Work:* FPO registration, farmer membership, produce registration, grade/quantity lot aggregation, bulk selling requests, and deterministic proceeds distribution among participating farmers.
   - *Files:* `backend/app/api/fpo.py` (new), `backend/app/services/fpo_service.py` (new), `frontend/src/pages/FpoHub.tsx` (new).
8. **P1.2 Market-Specific RAG & Voice Polish:**
   - *Work:* Add e-NAM, grading, storage, and FPO knowledge chunks to `rag_service.py`; verify Sarvam/Web Speech TTS & STT in Telugu, Hindi, and English.
   - *Files:* `backend/app/services/rag_service.py`, `voice_service.py`.

### P2 — Optional Enhancements
9. **P2.1 Weather Spoilage/Transit Alerts in Dispatch:** Surface `weather_service.py` rain warnings on the Order Dispatch / Market Comparison screen.
10. **P2.2 Offline Selling Request Queue:** Extend `frontend/src/services/db.ts` sync queue to draft selling requests offline.
11. **P2.3 Alembic Migrations:** Add formal schema migrations when moving from SQLite prototype to production PostgreSQL.

---

## 12. Risks, Dependencies & Unresolved Questions

1. **Target Geography (BLOCKING — Rule 14):** The existing codebase is hardcoded to **Bihar** (`Patna`, `Rohtas`, etc., plus `bho`/`mai` languages), while MANDISETU requires **Telugu, Hindi, and English**. Which **state(s) and districts** (e.g., Telangana, Andhra Pradesh, or multi-state) should MANDISETU target?
2. **AGMARKNET API Key & Live Data:** `AGMARKNET_API_KEY` is currently unconfigured (`MARKET_MODE=unavailable`). Whether `data.gov.in` resource `9ef84268-d588-465a-a308-a864a43d0070` returns `grade` and `variety` consistently for the chosen target state is **unverified** until tested with a live key.
3. **Gemini API Key & Model Availability:** `GEMINI_API_KEY` is empty in `.env.example`. Live Gemini responses (`gemini-3.5-flash-lite`) are **unverified** in this environment without a key.
4. **Voice Provider for Telugu:** `voice_service.py` currently only maps `hi` and `en` for Sarvam AI (`bulbul:v2`). Telugu (`te-IN`) support in Sarvam vs. browser Web Speech API needs verification.
5. **Payment Gateway Scope:** Confirm whether hackathon Transaction Management uses simulated/recorded payment status (`pending` / `paid` with UTR/reference number) rather than live Razorpay/UPI integration.

---

## 13. Concise Audit Summary

- **Reusable Foundation (Engineering Estimate):** **~35–40%** of the total required MANDISETU codebase is reusable as a foundation *(engineering estimate based on inspecting all backend/frontend modules, not a measured LOC/automated metric)*.
- **Retain Without Modification:** Auth/password hashing/token revocation (`security.py`), rate limiting, `health.py`, `FormattedText.tsx`, `sw.js`/PWA shell, and `weather_service.py` (as a helper).
- **Requires Modification:** `auth.py` (add RBAC roles), `farmer.py` & `Profile.tsx` (remove Bihar hardcoding, add state/FPO context), `markets.py` & `market_service.py` (add grade, DB cache fallback), `ai_service.py` & `rag_service.py` (ground in deterministic calculations + market knowledge), `translations/*` & `voice_service.py` (add Telugu `te`), `Layout.tsx` & `App.tsx` (rebrand & restructure nav).
- **Must Be Built From Scratch:** Deterministic Net Realization Calculator, Market Comparison Engine, FPO Management & Collective Lot Aggregation + Proceeds Distribution, Buyer Marketplace & Verification Workflow, Admin Approval Dashboard, and Offers/Orders/Delivery/Transaction Tracking.
- **Exclude From Main Product Navigation (Keep Code Intact):** `Diagnosis` (`/diagnosis`), `Recommendations` (`/recommendations`), `Knowledge` (`/knowledge`), and standalone `Weather` (`/weather`) / `Schemes` (`/schemes`).
- **Recommended Implementation Sequence:**
  1. Confirm target state/districts & geography.
  2. Rebrand, add Telugu (`te`), and implement RBAC (`farmer`, `fpo_admin`, `buyer`, `admin`).
  3. Build Market Intelligence + Deterministic Net Realization + Market Comparison + Grounded Gemini Advisor.
  4. Build Verified Buyer Marketplace + Admin Approval + Selling Requests/Offers/Orders/Transactions.
  5. Build FPO Management, Collective Lot Aggregation, and Proceeds Distribution.
