# MANDISETU — Complete System Architecture

**Foundation Repository:** `https://github.com/abhhe/agritech`  
**Stack:** FastAPI + SQLAlchemy (SQLite/PostgreSQL) | React 19 + TypeScript + Vite + Tailwind CSS v4 + IndexedDB PWA

---

## 1. High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client ["Client Layer (Mobile-First React 19 + PWA)"]
        Router["App Router (Role-Aware Navigation)"]
        I18N["i18n Engine (te / hi / en)"]
        VoiceUI["Voice Input & TTS (Web Speech / Sarvam)"]
        IDB["IndexedDB Cache & Offline Queue (db.ts)"]
    end

    subgraph API ["FastAPI Backend (/api)"]
        Auth["Auth & RBAC (auth.py, security.py)"]
        MarketAPI["Market Intelligence & Comparison (markets.py)"]
        FPOAPI["FPO & Collective Selling (fpo.py)"]
        BuyerAPI["Buyer Marketplace (buyers.py)"]
        OrderAPI["Requests, Offers, Orders, Txns (orders.py)"]
        AdminAPI["Admin Verification & Governance (admin.py)"]
    end

    subgraph Domain ["Deterministic & AI Domain Services"]
        MarketSvc["market_service.py (AGMARKNET + DB Cache)"]
        NetCalc["net_realization_service.py (Deterministic Math)"]
        Advisor["market_advisor_service.py (Grounded Gemini)"]
        FPOSvc["fpo_service.py (Lot Aggregation & Proceeds Split)"]
        VoiceSvc["voice_service.py (Sarvam / Fallback)"]
    end

    subgraph Data ["Persistence & External APIs"]
        DB[(SQLite / PostgreSQL)]
        AGMARKNET["AGMARKNET (data.gov.in)"]
        Gemini["Google Gemini API"]
    end

    Router --> I18N & VoiceUI & IDB
    Router --> Auth & MarketAPI & FPOAPI & BuyerAPI & OrderAPI & AdminAPI
    MarketAPI --> MarketSvc & NetCalc & Advisor
    FPOAPI --> FPOSvc
    Advisor --> Gemini
    MarketSvc --> AGMARKNET
    Auth & MarketSvc & FPOSvc & BuyerAPI & OrderAPI & AdminAPI --> DB
```

---

## 2. End-to-End Workflows by Role

### 2.1 Farmer End-to-End Selling Workflow
1. **Login / Registration:** Farmer logs in via `Profile.tsx` / `AuthModal` → `POST /api/auth/login` (`users`, `farmer_profiles`).
2. **Farmer Dashboard:** Views active produce, open offers, and recent prices (`Dashboard.tsx` → `GET /api/farmer/dashboard`).
3. **Register Available Produce:** Enters commodity, variety, grade (`FAQ`/`Grade A`/`Grade B`), quantity (quintals), and district (`ProduceForm` → `POST /api/fpo/produce` or `/api/markets/produce`).
4. **Retrieve Market Prices:** Fetches live AGMARKNET or cached/sample prices filtered by state, district, commodity, grade (`MandiPrices.tsx` → `GET /api/markets/prices`).
5. **Compare Markets & Calculate Net Realization:** Submits commodity, grade, quantity, and origin district → `POST /api/markets/compare` invokes `net_realization_service.py` to compute gross value, transport, handling, mandi fees, and net realization across available markets and buyer demands.
6. **Obtain Gemini Market Recommendations:** Clicks "Explain with AI" → `POST /api/markets/ai-advice` sends the deterministic comparison JSON to `market_advisor_service.py` (Gemini explains *why* the top option wins, cost impacts, and risks in `te`/`hi`/`en`).
7. **Explore Buyers or FPO Collective Selling:**
   - *Direct:* Browses verified buyer demands (`BuyerMarketplace.tsx` → `GET /api/buyers/demands`) and submits a selling request (`POST /api/orders/requests`).
   - *Collective:* Joins an FPO (`POST /api/fpo/{id}/join`) and pools produce into an `aggregated_lot` (`POST /api/fpo/lots/contribute`).
8. **Evaluate & Accept Offer:** Reviews incoming `buyer_offers` (`OrdersTransactions.tsx` → `GET /api/orders/requests/{id}/offers`), accepts one (`POST /api/orders/offers/{id}/accept`), which atomically creates a `selling_order`.
9. **Track Dispatch, Delivery & Payment:** Tracks status transitions (`confirmed` → `dispatched` → `in_transit` → `delivered` → `completed`) and `transactions` payment status (`paid`/`pending`).

### 2.2 FPO Administrator Workflow
```mermaid
flowchart LR
    L["Login (fpo_admin)"] --> M["Manage FPO Profile & Commission"]
    M --> A["Approve Farmer Members"]
    A --> P["Review Member Produce Listings"]
    P --> G["Aggregate by Commodity & Grade into Bulk Lot"]
    G --> R["Publish Bulk Selling Request"]
    R --> O["Evaluate & Accept Bulk Buyer Offer"]
    O --> D["Track Bulk Dispatch & Payment"]
    D --> S["Run Deterministic Proceeds Split to Farmers"]
```

### 2.3 Buyer Workflow
```mermaid
flowchart LR
    R["Register (role=buyer)"] --> V["Submit Business & License Details (pending)"]
    V --> W["Wait for Admin Approval (verified)"]
    W --> D["Post Buyer Demand (Commodity, Grade, Qty, Price)"]
    W --> S["Search Open Farmer/FPO Selling Requests"]
    S --> O["Submit Buyer Offer"]
    O --> T["If Accepted: Update Delivery & Record Payment"]
```

### 2.4 Platform Administrator Workflow
```mermaid
flowchart LR
    A["Login (admin)"] --> Q["Review Pending Buyer & FPO Verifications"]
    Q --> Decision{"Approve or Reject?"}
    Decision -->|Approve| V["Set verification_status='verified'"]
    Decision -->|Reject| Rj["Set verification_status='rejected' + reason"]
    A --> M["Monitor AGMARKNET Freshness & Demo Data Flags"]
    A --> Tx["Monitor Orders, Transactions & Disputes"]
```

---

## 3. Market Intelligence Engine Design

1. **Multi-Tier Price Retrieval (`market_service.py`):**
   - **Tier 1 (Live AGMARKNET):** If `MARKET_MODE=agmarknet` and `AGMARKNET_API_KEY` is set, query `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`. Extract `variety` and `grade` when present, normalize units to `Rs/Quintal`, and persist to `cached_market_records`.
   - **Tier 2 (Fresh DB Cache Fallback):** If AGMARKNET times out or rate-limits, query `cached_market_records` (`is_sample=False`, `fetched_at >= now - 48h`) and mark response `source="AGMARKNET (Cached)"` with exact `price_date`.
   - **Tier 3 (Honest Unavailable / Opt-In Demo):** If no live or recent cached records exist, return `available=False` unless `include_sample=True`, in which case return clearly labeled `is_sample=True` demonstration records.
2. **Comparison & Ranking Logic:**
   - Markets are **never** ranked by `modal_price` alone.
   - Each candidate market (plus eligible verified buyer demands) is passed through `net_realization_service.py` using the farmer's `quantity_qtl` and `origin_district`.
   - Results are sorted descending by **`net_realization`**, surfacing cases where a slightly lower-price nearby market beats a distant higher-price mandi due to lower transport and handling costs.

---

## 4. Deterministic Net Realization Engine (`net_realization_service.py`)

All financial math executes in pure Python with `Decimal` or rounded `float` (`round(val, 2)`), completely isolated from Gemini:

- **Inputs & Validation:**
  - `modal_price_per_qtl > 0` (INR/Quintal)
  - `quantity_qtl > 0` (Quintals; `1 Quintal = 100 kg`)
  - `distance_km >= 0` (from `transport_cost_rules` or user override)
  - `cost_per_km_per_qtl >= 0`, `base_loading_cost >= 0`
  - `handling_cost_per_qtl >= 0` (bagging, weighing, loading/unloading)
  - `mandi_fee_pct` (`0.0` to `10.0`), `commission_pct` (`0.0` to `10.0`), `other_expenses >= 0`
- **Formulas:**
  - `gross_value = modal_price_per_qtl * quantity_qtl`
  - `transport_cost = (distance_km * cost_per_km_per_qtl * quantity_qtl) + base_loading_cost` (or `custom_transport_cost` if provided)
  - `handling_cost = handling_cost_per_qtl * quantity_qtl`
  - `market_charges = gross_value * ((mandi_fee_pct + commission_pct) / 100.0)`
  - `total_expenses = transport_cost + handling_cost + market_charges + other_expenses`
  - `net_realization = gross_value - total_expenses`
  - `net_per_quintal = net_realization / quantity_qtl`
  - `cost_per_quintal = total_expenses / quantity_qtl`
- **Comparison Delta:**
  - `delta_vs_best = option.net_realization - best_option.net_realization`
  - `delta_vs_headline_top = option.net_realization - highest_modal_price_option.net_realization`

---

## 5. Security & Authorization Architecture

- **Token Extension:** `create_session_token(user_id, username, role)` embeds `role` in the HMAC-signed payload (backward-compatible check in `verify_session_token`).
- **Dependencies:**
  - `get_current_user` (raises `401` if unauthenticated)
  - `require_role(*allowed_roles)` (raises `403` if `user.role not in allowed_roles`)
  - Ownership checks on every `PUT`/`DELETE`/accept/dispatch endpoint (`resource.owner_id == current_user.id` or `admin`).
- **Rate Limiting & Upload Validation:** Reuse `check_rate_limit` from `security.py` and existing CORS configuration from `config.py`.
