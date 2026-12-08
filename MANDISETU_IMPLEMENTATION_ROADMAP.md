# MANDISETU — Implementation Roadmap (P0 / P1 / P2)

**Guiding Principle:** Prioritize a complete, testable end-to-end farmer selling workflow over disconnected screens. Each stage produces runnable backend tests (`tests/test_api.py`) and frontend checks (`npm run lint && npm test && npm run build`).

---

## Stage 0 — Pre-Implementation Prerequisite (Unresolved Question)
- **Confirm Target Geography:** Replace hardcoded Bihar defaults (`backend/app/services/weather_service.py`, `frontend/src/constants/bihar.ts`) with the confirmed target state(s) and districts (e.g., Telangana / Andhra Pradesh / multi-state) before editing regional metadata.

---

## Stage 1 (P0) — Core Foundation, Localization & RBAC

| Task | Description | Reused / Modified Files | New Files | Dependencies |
|---|---|---|---|---|
| **P0.1** | Rebrand to **MANDISETU** & add **Telugu (`te`)** UI translations + voice codes | `frontend/src/translations/index.ts`, `Layout.tsx`, `Settings.tsx`, `backend/app/core/config.py`, `voice_service.py` | `frontend/src/translations/te.ts`, `frontend/src/constants/regions.ts` | Target geography confirmed |
| **P0.2** | Implement **RBAC** (`farmer`, `fpo_admin`, `buyer`, `admin`) in `users` & JWT/HMAC tokens | `backend/app/models/entities.py`, `core/security.py`, `api/auth.py`, `schemas/farmer.py` | — | None |
| **P0.3** | Update Navigation & Hide Legacy Agronomy Pages from Primary Nav | `frontend/src/App.tsx`, `components/Layout.tsx`, `pages/Landing.tsx` | — | P0.1, P0.2 |

*Testable Milestone 1:* Users can register/login as `farmer`, `fpo_admin`, `buyer`, or `admin` and switch UI cleanly between Telugu, Hindi, and English.

---

## Stage 2 (P0) — Market Intelligence, Net Realization & Gemini Advisor

| Task | Description | Reused / Modified Files | New Files | Dependencies |
|---|---|---|---|---|
| **P0.4** | Add `markets`, `transport_cost_rules`, `market_comparisons`, `ai_market_insights` tables & extend `cached_market_records` with `grade`/`variety` | `backend/app/models/entities.py`, `services/market_service.py`, `api/markets.py` | `backend/app/schemas/mandisetu_market.py` | P0.2 |
| **P0.5** | Build **Deterministic Net Realization & Market Comparison Engine** (`/api/markets/net-realization`, `/api/markets/compare`) | `backend/app/api/markets.py` | `backend/app/services/net_realization_service.py` | P0.4 |
| **P0.6** | Build **Grounded Gemini AI Market Advisor** (`/api/markets/ai-advice`) with deterministic fallback | `backend/app/services/ai_service.py`, `api/markets.py` | `backend/app/services/market_advisor_service.py` | P0.5 |
| **P0.7** | Extend `MandiPrices.tsx` (grade filter, provenance badges) & build `MarketComparison.tsx` | `frontend/src/pages/MandiPrices.tsx`, `services/api.ts` | `frontend/src/pages/MarketComparison.tsx` | P0.5, P0.6 |

*Testable Milestone 2:* Farmer selects commodity, grade, quantity, and district → sees ranked markets by net realization + grounded Gemini explanation in `te`/`hi`/`en`.

---

## Stage 3 (P0) — Verified Buyers, Selling Requests, Offers, Orders & Transactions

| Task | Description | Reused / Modified Files | New Files | Dependencies |
|---|---|---|---|---|
| **P0.8** | Add `produce_listings`, `buyer_profiles`, `buyer_demands`, `selling_requests`, `buyer_offers`, `selling_orders`, `delivery_tracking`, `transactions` | `backend/app/models/entities.py`, `main.py` | `backend/app/api/buyers.py`, `api/orders.py`, `api/admin.py`, `schemas/trade.py` | P0.2 |
| **P0.9** | Build `BuyerMarketplace.tsx`, `OrdersTransactions.tsx`, `AdminVerification.tsx`, and refactor `Dashboard.tsx` | `frontend/src/pages/Dashboard.tsx`, `services/api.ts`, `App.tsx` | `BuyerMarketplace.tsx`, `OrdersTransactions.tsx`, `AdminVerification.tsx` | P0.8 |

*Testable Milestone 3 (Complete Hackathon E2E):* Buyer registers → Admin approves buyer → Buyer posts demand → Farmer registers produce & submits selling request → Buyer submits offer → Farmer accepts offer → Order confirmed → Dispatch/Delivery/Payment tracked end-to-end.

---

## Stage 4 (P1) — FPO Management & Collective Selling

| Task | Description | Reused / Modified Files | New Files | Dependencies |
|---|---|---|---|---|
| **P1.1** | Add `fpos`, `fpo_members`, `aggregated_lots`, `fpo_proceeds_distributions` & FPO endpoints | `backend/app/models/entities.py`, `main.py` | `backend/app/api/fpo.py`, `services/fpo_service.py`, `schemas/fpo.py` | P0.8 |
| **P1.2** | Build `FpoHub.tsx` (join FPO, approve members, pool produce by grade, bulk sell, split proceeds) | `frontend/src/App.tsx`, `services/api.ts` | `frontend/src/pages/FpoHub.tsx` | P1.1 |
| **P1.3** | Expand `rag_service.py` with market/grading/FPO chunks & tune Telugu voice (`te-IN`) | `backend/app/services/rag_service.py`, `voice_service.py` | — | P0.1, P0.6 |

*Testable Milestone 4:* Multiple farmers join an FPO, pool produce into a single graded lot, sell in bulk to a verified buyer, and view deterministic per-farmer payout splits.

---

## Stage 5 (P2) — Optional Enhancements

| Task | Description | Files | Dependencies |
|---|---|---|---|
| **P2.1** | Surface `weather_service.py` rain/spoilage alerts during harvest & order dispatch | `MarketComparison.tsx`, `OrdersTransactions.tsx` | P0.7, P0.9 |
| **P2.2** | Extend IndexedDB `syncQueue` (`db.ts`) for offline produce/selling request drafts | `frontend/src/services/db.ts` | P0.9 |
| **P2.3** | Add Alembic database migrations for production PostgreSQL deployments | `backend/alembic/` (new) | P1.1 |
