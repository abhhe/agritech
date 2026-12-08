# MANDISETU — Final Product Requirements Document (PRD)

**Project Name:** MANDISETU — AI-Powered Agricultural Market Intelligence Platform  
**Foundation Repository:** `https://github.com/abhhe/agritech` (Kisan Saathi AI)  
**Document Status:** Planning & Architecture Blueprint (Pre-Implementation)

---

## 1. Product Vision & Scope Boundaries

MANDISETU empowers smallholder farmers and Farmer Producer Organizations (FPOs) to maximize **net realization**—not just headline mandi price—by combining transparent market price intelligence, deterministic cost-and-return calculation, grounded Google Gemini explanations, collective FPO selling, and verified buyer connectivity with end-to-end order and payment tracking in **Telugu (`te`), Hindi (`hi`), and English (`en`)**.

### Audit Alignment Summary
- **Retain & Reuse:** Auth/PBKDF2/HMAC token security (`backend/app/core/security.py`), rate limiting, health/status (`backend/app/api/health.py`), PWA/IndexedDB (`frontend/src/services/db.ts`, `frontend/public/sw.js`), `FormattedText.tsx`, `weather_service.py` (helper only).
- **Modify & Extend:** `auth.py` (RBAC), `farmer.py` & `Profile.tsx` (parameterize geography, add FPO context), `market_service.py` & `MandiPrices.tsx` (grade/variety, DB cache fallback, live/sample badges), `ai_service.py` & `rag_service.py` (market-grounded prompts & knowledge), `translations/*` & `voice_service.py` (add Telugu `te`).
- **Exclude From Primary Navigation (Retain Code Intact):** `Diagnosis` (`/diagnosis`), `Recommendations` (`/recommendations`), `Knowledge` (`/knowledge`), standalone `Weather` (`/weather`), and `Schemes` (`/schemes`).

---

## 2. User Roles & Permission Matrix

| Role | Code | Core Capabilities | Strict Authorization Boundaries |
|---|---|---|---|
| **Farmer** | `farmer` | Manage profile, register produce, view prices, compare markets, calculate net realization, get Gemini advice, join FPOs, submit selling requests, accept/reject offers, track orders & payments | Can only edit/view own `farmer_profiles`, `produce_listings`, `selling_requests`, and own `selling_orders`. Cannot approve buyers or alter FPO lots. |
| **FPO Administrator** | `fpo_admin` | Manage FPO profile, approve/manage `fpo_members`, review member produce, create `aggregated_lots`, submit bulk `selling_requests`, accept/reject bulk `buyer_offers`, distribute proceeds | Can only manage the FPO(s) where `fpos.admin_user_id == current_user.id`. Cannot verify buyers globally. |
| **Buyer** | `buyer` | Register buyer profile, submit verification docs/info, post `buyer_demands`, search open `produce_listings` / `aggregated_lots`, submit/update `buyer_offers`, update dispatch/delivery/payment on accepted orders | Cannot post live demands or submit offers until `verification_status == 'verified'` (unless explicitly marked `is_demo=True` in sandbox demo mode, never labeled verified). Can only view/edit own `buyer_profiles` and `buyer_offers`. |
| **Platform Administrator** | `admin` | Manage users, approve/reject `buyer_profiles` & `fpos`, monitor AGMARKNET freshness, manage demo data flags, monitor transactions, resolve disputes | Full read/moderation access across verification queues and disputes; cannot fabricate live AGMARKNET prices. |

---

## 3. Module-by-Module Functional Specifications (14 Modules)

### Module 1: Farmer Dashboard
- **Purpose:** Central command view for a farmer's selling readiness, active listings, recent market comparisons, open offers, and order status.
- **Target User:** Farmer (`farmer`)
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `client_id` / authenticated `user_id`, farmer's `district`, `primary_crop`.
- **Outputs:** Summary cards (registered produce, active selling requests, pending offers, active orders, FPO membership status), quick actions to Compare Markets or Register Produce.
- **Dependencies:** Farmer Profile, Produce Listings, Selling Requests, Orders, Market Intelligence.
- **Code Reuse:** Refactor `frontend/src/pages/Dashboard.tsx` (replace weather/diagnosis cards with market/selling cards).

### Module 2: Market Price Intelligence
- **Purpose:** Display transparent commodity prices across markets with clear provenance (`source`, `price_date`, `is_sample`).
- **Target User:** All roles (public/guest read allowed).
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `state`, `district`, `market_id`, `commodity`, `grade`, `include_sample`.
- **Outputs:** List of `MarketPriceItem` records showing market name, commodity, variety, grade, min/max/modal price, unit (`Rs/Quintal`), price date, source, and Live vs. Sample badge.
- **Dependencies:** `market_service.py`, `cached_market_records` / `market_prices`.
- **Code Reuse:** Extend `backend/app/api/markets.py`, `backend/app/services/market_service.py`, `frontend/src/pages/MandiPrices.tsx`.

### Module 3: Multi-Market Price Comparison
- **Purpose:** Compare multiple selling channels (nearby APMCs, distant mandis, FPO bulk channel, verified buyer demands) side-by-side for a specific commodity, grade, and quantity.
- **Target User:** Farmer, FPO Admin.
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `commodity`, `grade`, `quantity_qtl`, `origin_district`, optional custom transport/handling overrides.
- **Outputs:** Ranked list of selling options ordered by **Estimated Net Realization** (highest first), showing gross value, total costs, net realization, net per quintal, and price-vs-net-return delta.
- **Dependencies:** Market Price Intelligence, Net Realization Calculator, Buyer Marketplace.
- **Code Reuse:** New backend service + `MarketComparison.tsx`.

### Module 4: Net Realization Calculator
- **Purpose:** Deterministic backend calculation of actual farmer take-home return after all selling expenses.
- **Target User:** Farmer, FPO Admin.
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `modal_price_per_qtl`, `quantity_qtl`, `distance_km` (or `transport_cost_per_qtl`), `handling_cost_per_qtl`, `mandi_fee_pct`, `commission_pct`, `other_expenses`.
- **Outputs:** `gross_value`, `transport_cost`, `handling_cost`, `market_charges`, `other_expenses`, `total_expenses`, `net_realization`, `net_per_quintal`, `cost_per_quintal`.
- **Dependencies:** `markets`, `transport_cost_rules`.
- **Code Reuse:** New `backend/app/services/net_realization_service.py`.

### Module 5: Gemini AI Market Advisor
- **Purpose:** Explain deterministic market comparison results, cost drivers, data gaps, and market risks in simple regional language (`te`, `hi`, `en`).
- **Target User:** Farmer, FPO Admin.
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** Pre-computed `MarketComparison` JSON, `commodity`, `grade`, `quantity_qtl`, `district`, `language`, optional buyer offer context.
- **Outputs:** Structured explanation (recommended option, why it wins on net realization, key cost/risk factors, missing-data caveats, non-guarantee disclaimer).
- **Dependencies:** Net Realization Calculator, Market Comparison, `ai_service.py` / Gemini API.
- **Code Reuse:** Extend `backend/app/services/ai_service.py` & `rag_service.py` into `market_advisor_service.py`.

### Module 6: FPO Management
- **Purpose:** Register FPOs, manage FPO profiles, and onboard/approve farmer members.
- **Target User:** FPO Admin (`fpo_admin`), Farmer (`farmer` joining), Platform Admin.
- **Mandatory vs. Optional:** Mandatory (P1 — core requirement D).
- **Inputs:** FPO name, registration number, state, district, commission %, farmer join request.
- **Outputs:** FPO directory, membership status (`pending`/`active`), member roster.
- **Dependencies:** Auth/RBAC, Farmer Profile.
- **Code Reuse:** New `fpo.py`, `FpoHub.tsx`.

### Module 7: Collective Selling (Aggregation & Proceeds Distribution)
- **Purpose:** Pool individual farmer produce by commodity & grade into bulk `aggregated_lots`, solicit bulk buyer offers, and deterministically split net proceeds among participating farmers.
- **Target User:** FPO Admin, Farmer.
- **Mandatory vs. Optional:** Mandatory (P1 — core requirement D).
- **Inputs:** Individual `produce_listings`, target lot grade/price, accepted bulk order net payout.
- **Outputs:** Aggregated lot totals, bulk selling request, per-farmer `fpo_proceeds_distributions` ledger (`share_pct`, `gross_share`, `fpo_commission`, `net_payout`).
- **Dependencies:** FPO Management, Produce Listings, Buyer Offers, Selling Orders.
- **Code Reuse:** New `fpo_service.py`, `FpoHub.tsx`.

### Module 8: Buyer Marketplace
- **Purpose:** Allow verified buyers to publish commodity/grade/quantity demand listings and discover available farmer/FPO produce.
- **Target User:** Buyer (`buyer`), Farmer (`farmer`), FPO Admin (`fpo_admin`).
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** Commodity, grade, required quantity, offered price, delivery location, valid-until date.
- **Outputs:** Searchable buyer demand cards clearly displaying verification badge (`Verified` vs. `Pending/Demo — Not Verified`).
- **Dependencies:** Buyer Verification, Produce Listings.
- **Code Reuse:** New `buyers.py`, `BuyerMarketplace.tsx`.

### Module 9: Buyer Verification
- **Purpose:** Capture buyer business credentials (GST/APMC license/business type) and enforce admin approval before granting verified status.
- **Target User:** Buyer (`buyer`), Platform Admin (`admin`).
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** Business name, buyer type, license/GST number, district, state.
- **Outputs:** `verification_status` (`pending` | `verified` | `rejected`), audit timestamp, admin reviewer ID.
- **Dependencies:** Auth/RBAC, Admin Dashboard.
- **Code Reuse:** New `buyers.py`, `admin.py`, `AdminVerification.tsx`.

### Module 10: Buyer Offers & Negotiations
- **Purpose:** Enable farmers/FPOs to create selling requests and receive, evaluate, accept, or reject buyer offers.
- **Target User:** Farmer, FPO Admin, Buyer.
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `selling_request_id`, `offered_price_per_qtl`, `quantity_qtl`, `transport_borne_by`, notes.
- **Outputs:** Offer lifecycle state (`pending` → `accepted` / `rejected` / `withdrawn`); accepting an offer automatically creates a `selling_order`.
- **Dependencies:** Buyer Marketplace, Produce Listings, Aggregated Lots.
- **Code Reuse:** New `orders.py`, `OrdersTransactions.tsx`.

### Module 11: Order Tracking
- **Purpose:** Track confirmed selling orders from confirmation through dispatch, transit, and delivery confirmation.
- **Target User:** Farmer, FPO Admin, Buyer.
- **Mandatory vs. Optional:** Mandatory (P0)
- **Inputs:** `order_id`, status transition (`confirmed` → `dispatched` → `in_transit` → `delivered` → `completed`), vehicle number, remarks.
- **Outputs:** Chronological `delivery_tracking` timeline and current order status.
- **Dependencies:** Buyer Offers.
- **Code Reuse:** New `orders.py`, `OrdersTransactions.tsx`.

### Module 12: Transaction Management
- **Purpose:** Record and display payment status (`pending`, `escrow`, `paid`, `failed`), payment reference numbers, and historical settlements.
- **Target User:** Farmer, FPO Admin, Buyer, Platform Admin.
- **Mandatory vs. Optional:** Mandatory (P0 for status tracking; P2 for live payment gateway).
- **Inputs:** `order_id`, `amount`, `payment_method`, `payment_status`, `reference_no`.
- **Outputs:** Transaction ledger and FPO proceeds payout status.
- **Dependencies:** Order Tracking, Collective Selling.
- **Code Reuse:** New `orders.py`, `OrdersTransactions.tsx`.

### Module 13: Admin Dashboard
- **Purpose:** Platform governance for buyer/FPO verification, market data freshness monitoring, demo data controls, and dispute resolution.
- **Target User:** Platform Admin (`admin`).
- **Mandatory vs. Optional:** Mandatory (P0 for verification queue; P1 for dispute/freshness monitoring).
- **Inputs:** Verification decisions, dispute status updates, market refresh triggers.
- **Outputs:** Pending verification queue, AGMARKNET cache age metrics, transaction/dispute overview.
- **Dependencies:** Buyer Verification, Market Intelligence, Transactions.
- **Code Reuse:** New `admin.py`, `AdminVerification.tsx`.

### Module 14: Multilingual & Voice Accessibility
- **Purpose:** Deliver the entire MANDISETU experience in **Telugu (`te`), Hindi (`hi`), and English (`en`)** with simple farmer-friendly wording and voice input/output.
- **Target User:** All users (especially low-literacy farmers).
- **Mandatory vs. Optional:** Mandatory (P0 for `te`/`hi`/`en` UI & Gemini prompts; P1 for Telugu Sarvam/Web Speech voice tuning).
- **Inputs:** Selected language (`te` | `hi` | `en`), voice audio/text.
- **Outputs:** Translated UI strings, localized Gemini advice, spoken audio/Web Speech playback.
- **Dependencies:** `AppContext.tsx`, `translations/`, `voice_service.py`, `ai_service.py`.
- **Code Reuse:** Extend `frontend/src/translations/`, `Settings.tsx`, `voice_service.py`.
