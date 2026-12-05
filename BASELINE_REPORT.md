# Kisan Saathi AI — Baseline Report

**Captured:** 2026-12-05T12:12:00+05:30

## 1. Existing Architecture Summary
- **Frontend:** React 19, Vite 6, TypeScript, Tailwind CSS v4, React Router v7, Lucide Icons, `idb` (IndexedDB), Service Worker (`kisan-saathi-v2`), 11 lazy-loaded pages.
- **Backend:** Python 3.14, FastAPI, Pydantic Settings, SQLAlchemy ORM (SQLite local, PostgreSQL-ready), `httpx`.
- **Database:** 14 normalized tables (`users`, `farmer_profiles`, `farms`, `crops`, `farming_sessions`, `conversations`, `messages`, `crop_diagnoses`, `recommendations`, `saved_articles`, `cached_market_records`, `user_preferences`, `rate_limit_records`, `revoked_tokens`).

## 2. Baseline Measurements (Before Phase 2–8 Improvements)
- **Backend Dependency Check (`pip check`):** `No broken requirements found.`
- **Backend Test Suite (`tests/test_api.py`):** `Ran 10 tests in 1.877s — OK (skipped=1)` (9 passed, 0 failed, 1 skipped: `test_07_live_gemini_integration` due to unset `GEMINI_API_KEY`).
- **Frontend ESLint (`npm run lint`):** `0 errors, 5 warnings` (4 `react-refresh/only-export-components` in `AppContext.tsx`, 1 `react-hooks/exhaustive-deps` in `Diagnosis.tsx`).
- **Frontend Vitest + axe-core (`npm test`):** `4 passed (4)` in `3.02s` (with React `act(...)` warnings in stderr on `Diagnosis`, `Weather`, `MandiPrices`, `Profile`).
- **Frontend Production Build (`tsc -b && vite build`):** Passed in `3.10s`.
  - Main JS bundle: `293.80 kB` (`92.94 kB` gzipped)
  - CSS bundle: `24.64 kB` (`5.48 kB` gzipped)
  - Lazy route chunks: `4.43 kB` – `11.74 kB`
- **Live API Latency (previously observed):** `/health` `145.5 ms`, `/api/weather` `19.3 ms`, `/api/knowledge` `16.0 ms`.
- **External Credentials Status:** `GEMINI_API_KEY` and `AGMARKNET_API_KEY` not configured in `backend/.env` (fallback / unavailable states active).

## 3. Baseline Gaps Identified for Phase 2–9
1. **Code Quality:** 5 ESLint warnings (`AppContext.tsx` non-component exports, `Diagnosis.tsx` `useCallback` / `useEffect` dep); `act(...)` warnings in `App.test.tsx`.
2. **Security & Audit:** Need `npm audit --omit=dev` verification and SSRF/input-sanitization audit on external URLs/inputs.
3. **Efficiency:** `AppContext.tsx` constants can be extracted to a shared `constants/bihar.ts` module for clean Vite Fast Refresh and smaller context chunk.
4. **Testing:** Need Python `coverage` measurement (`trace` / `coverage`), expanded negative tests (DB failure simulation, malformed Gemini JSON response, expired cache, concurrent rate-limit requests), and expanded Vitest tests covering all 11 pages + offline/reconnect behavior.
5. **Accessibility:** Need `aria-current="page"` on active nav links, keyboard focus & 200% zoom check verification, and `axe-core` coverage on `Recommendations`, `Schemes`, `Knowledge`, and `Settings`.
6. **Documentation:** Need `DEMO_GUIDE.md` and `FINAL_HACKATHON_AUDIT.md`.
