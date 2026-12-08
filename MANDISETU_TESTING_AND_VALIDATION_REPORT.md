# MANDISETU — Testing, Debugging & Validation Report

**Validation Date:** December 8, 2026  
**Scope:** Complete P0 implementation (`abhhe/agritech` transformed into MANDISETU)  
**Test Environment:** Isolated SQLite test databases (`test_kisan_suite.db`, `qa_isolated.db`), FastAPI `TestClient`, live `uvicorn` HTTP check, Vitest + React Testing Library + `axe-core`, ESLint, and TypeScript/Vite production build.

---

## 1. Overall Testing Summary

- **Backend Automated Suite (`tests/test_api.py`):** **20 tests executed — 19 PASS, 1 SKIPPED** (`test_07_live_gemini_integration` skipped because `GEMINI_API_KEY` is not configured).
- **Live HTTP Server Startup (`uvicorn`):** **PASS** (`GET /health` returned `200 OK` with `{"status":"ok","app":"MANDISETU","database":"connected"}`).
- **Frontend Unit & Accessibility Suite (`vitest` + `axe-core`):** **5/5 PASS** (0 critical/serious accessibility violations across all 12 pages + Layout).
- **Frontend Lint & Build (`eslint` + `tsc -b && vite build`):** **PASS** (0 lint errors; production bundle built).
- **Defects Found & Fixed During QA:** **2 confirmed defects** identified, fixed with minimal targeted edits, and covered by new regression tests (`test_20_qa_regressions_zero_handling_and_invalid_target_buyer`).

---

## 2. Test Cases & Results Matrix

| Area | Test Case | Status | Evidence / Notes |
|---|---|---|---|
| **A. Startup** | Backend `uvicorn` startup & `/health` HTTP 200 | **PASS** | `{"status":"ok","app":"MANDISETU","database":"connected"}` |
| **A. Startup** | Frontend `tsc -b && vite build` | **PASS** | Production bundle built cleanly |
| **B. Auth & Profile** | Register (`farmer`, `buyer`, `fpo_admin`), Login, Logout & Token Revocation | **PASS** | `test_04`, `test_13`, `test_18` |
| **B. Auth & Profile** | Role escalation (`role="admin"` on `/api/auth/register`) | **PASS** | Rejected with `422 Unprocessable Entity` |
| **B. Auth & Profile** | Cross-user profile isolation (`farmer_b` reading `farmer_a`) | **PASS** | Rejected with `403 Forbidden` (`test_04`) |
| **C. Market Prices** | Unavailable live AGMARKNET + opt-in sample distinction + grade filter | **PASS** | `test_09`, `MandiPrices.tsx` |
| **C. Market Prices** | Live AGMARKNET upstream fetch (`data.gov.in`) | **BLOCKED** | `AGMARKNET_API_KEY` not configured in environment |
| **D. Market Comparison** | Ranking by net realization, sample data notice, headline vs. net note | **PASS** | `test_17` |
| **E. Net Realization** | Normal scenario (`gross - transport - handling - fees - other`) | **PASS** | `test_17` (`22000 - 720 = 21280.0`) |
| **E. Net Realization** | High transport cost (net realization < 0) | **PASS** | Verified in `qa_probe.py` (`200 OK`, negative net returned honestly) |
| **E. Net Realization** | Zero additional expenses & `custom_handling_per_qtl=0.0` | **PASS** | Fixed Defect #1; verified in `test_20` |
| **E. Net Realization** | Invalid quantity (`<= 0`) and negative price (`< 0`) | **PASS** | Rejected with `422` in `qa_probe.py` |
| **F. Gemini Advisor** | Grounded fallback in Telugu (`te`), Hindi (`hi`), English (`en`) + disclaimer | **PASS** | `test_17` (verified Telugu fallback) |
| **F. Gemini Advisor** | Mocked Gemini success & invalid key handling | **PASS** | `test_06`, `test_12` |
| **F. Gemini Advisor** | Live Gemini API call | **BLOCKED** | `GEMINI_API_KEY` not configured (`test_07` skipped) |
| **G. Buyers & Orders** | Unverified buyer blocked from posting demands (`403`) until admin approves | **PASS** | `test_18` |
| **G. Buyers & Orders** | E2E: Produce -> Selling Request -> Offer -> Accept -> Order -> Dispatch -> Delivery -> Payment | **PASS** | `test_19` |
| **G. Buyers & Orders** | Invalid `target_buyer_id` on selling request | **PASS** | Fixed Defect #2; returns `404` (`test_20`) |
| **H. Frontend UX & A11y** | `axe-core` audit across all pages, language switching (`te`/`hi`/`en`), error alerts | **PASS** | 5/5 Vitest suites pass (`App.test.tsx`) |
| **I. Live Browser E2E** | Interactive headless browser click-through against live server | **NOT TESTED** | Verified via Vitest/jsdom + `axe-core` + `TestClient` + live `uvicorn` `/health` |

---

## 3. Confirmed Bugs Discovered & Fixed

### Defect #1 — Falsy-Zero Bug on `custom_handling_per_qtl` for Verified Buyer Options
- **File & Function:** `backend/app/services/net_realization_service.py` → `compare_selling_options()`
- **Problem:** When a farmer explicitly entered `0` for `custom_handling_per_qtl`, verified buyer comparison cards still charged `₹15.0/qtl` (`₹150.0` on 10 qtl).
- **Root Cause:** `req.custom_handling_per_qtl or 15.0` treated `0.0` as falsy in Python.
- **Fix:** Changed to `req.custom_handling_per_qtl if req.custom_handling_per_qtl is not None else 15.0`.
- **Regression Test:** `test_20_qa_regressions_zero_handling_and_invalid_target_buyer` in `tests/test_api.py`.

### Defect #2 — Missing Foreign-Key Validation on `target_buyer_id` in Selling Requests
- **File & Function:** `backend/app/api/orders.py` → `create_selling_request()`
- **Problem:** Passing a non-existent `target_buyer_id=99999` returned `200 OK` in SQLite (and would raise `500 IntegrityError` in PostgreSQL).
- **Root Cause:** `target_buyer_id` was persisted without checking if `BuyerProfile` existed and was `verified`.
- **Fix:** Added explicit `BuyerProfile` lookup returning `404` if not found and `400` if not verified.
- **Regression Test:** `test_20_qa_regressions_zero_handling_and_invalid_target_buyer` in `tests/test_api.py`.

---

## 4. Security Findings

- **No Exposed Secrets:** `/api/status` and all API responses were checked; `GEMINI_API_KEY`, `AGMARKNET_API_KEY`, and `SECRET_KEY` are never returned to clients.
- **RBAC & Ownership Enforced:** `role="admin"` cannot be self-registered (`422`); unverified buyers cannot post demands or submit offers (`403`); cross-user profile/dashboard/request/order access is blocked (`403`).
- **SQL Injection Safety:** All database queries use SQLAlchemy ORM parameterized filters; SQLi payloads in query strings (`' OR 1=1--`) safely return empty results (`200`).
- **Rate Limiting:** Persistent sliding-window rate limiter (`check_rate_limit`) verified across restarts and concurrent requests (`test_10`, `test_11`).

---

## 5. Unverified External Integrations & Readiness Assessment

- **Unverified Integrations:** Live Google Gemini API (`GEMINI_API_KEY` unset), live AGMARKNET `data.gov.in` (`AGMARKNET_API_KEY` unset), and Sarvam AI TTS (`SARVAM_API_KEY` unset).
- **Hackathon Readiness Assessment (P0):** **READY FOR DEMO** with honest fallback/sample-data notices, or **PRODUCTION-READY FOR LIVE DEMO** once `GEMINI_API_KEY` and `AGMARKNET_API_KEY` are added to `.env`.
- **Next Step:** Awaiting user approval before beginning **P1** (FPO Management, Lot Aggregation, and Proceeds Distribution).
