# Kisan Saathi AI — Your Intelligent Farming Companion

## 1. Project Name
**Kisan Saathi AI** (*किसान साथी AI*) — *Your Intelligent Farming Companion*

## 2. Hackathon Context
Built for the **AgriTech Bihar Hackathon** to empower smallholder farmers across Bihar with accessible, trustworthy, mobile-first agricultural decision support.

## 3. Problem Being Addressed
Farmers in Bihar frequently make critical decisions—crop selection, sowing windows, irrigation timing, disease response, and produce marketing—with fragmented information, intermittent internet connectivity, basic Android smartphones, and a preference for Hindi or regional languages (Bhojpuri, Maithili).

## 4. Target Farmer Persona
- Uses an entry-level Android smartphone on 3G/4G or intermittent connectivity.
- Prefers **Hindi** (or Bhojpuri/Maithili) with simple, non-technical language.
- Needs clear, step-by-step guidance rather than cluttered analytics or unverified chemical prescriptions.

## 5. Proposed Solution
A lightweight, offline-friendly Progressive Web App (PWA) backed by a modular FastAPI service layer, SQLite/PostgreSQL-ready persistence, TF-IDF RAG grounding over Bihar agricultural practices, and optional Gemini multimodal AI integration.

## 6. Complete Feature List
1. **Landing Page (`/`)**: Clear introduction, language switcher, and direct entry to AI Assistant or Dashboard.
2. **Farmer Dashboard (`/dashboard`)**: Personalized greeting, live weather summary (only when available), primary AI & Diagnosis shortcuts, and real recorded activity counts.
3. **AI Farming Assistant (`/assistant`)**: Multi-turn Hindi/English/Bhojpuri(Beta)/Maithili(Beta) chat, clarifying follow-up questions, RAG grounding, voice input & spoken output (browser Web Speech), and conversation history.
4. **Crop Disease Diagnosis (`/diagnosis`)**: Photo upload/camera capture, image preview, crop & growth stage + symptoms, structured 7-part assessment, and diagnosis history.
5. **Smart Farming Recommendations (`/recommendations`)**: Context-aware 6-part plan (Irrigation, Sowing, Crop Care, Nutrient Management, Weather Precautions, Harvest Preparation) with source/confidence notes and save functionality.
6. **Weather Information (`/weather`)**: Live district weather & 3-day forecast via Open-Meteo (or honest unavailable error state).
7. **Mandi Prices (`/markets`)**: State/District/Market/Crop filters, AGMARKNET (`data.gov.in`) integration, honest unavailable state, and explicit sample demonstration toggle.
8. **Government Schemes (`/schemes`)**: Searchable Bihar & Central schemes with eligibility, benefits, documents, step-by-step procedure, official links, and last-verified dates.
9. **Farming Knowledge Centre (`/knowledge`)**: 10 searchable categories (Paddy, Wheat, Maize, Pulses, Vegetables, Irrigation, Soil health, Crop protection, Harvesting, Storage) with Bihar context and offline saving.
10. **Farmer Profile & History (`/profile`)**: Profile management, optional salted PBKDF2 account auth, conversation/diagnosis/recommendation history with delete controls.
11. **Settings & Language Preferences (`/settings`)**: Persistent language preference, offline sync toggle, voice toggle, consent controls, and cache clearing.

## 7. Technology Stack
- **Frontend:** React 19, Vite 6, TypeScript, Tailwind CSS v4, React Router v7, Lucide Icons, `idb` (IndexedDB).
- **Backend:** Python, FastAPI, Pydantic Settings, SQLAlchemy, `httpx`.
- **Database:** SQLite (local development), PostgreSQL-compatible via `DATABASE_URL`.
- **AI:** Google Gemini API (backend-only via `GEMINI_API_KEY`) + pure-Python TF-IDF RAG + deterministic tool orchestration.

## 8. System Architecture
```text
[React + Vite PWA (IndexedDB + Service Worker)]
        |  HTTPS / REST JSON + Bearer Token
        v
[FastAPI Backend (Rate Limiter + CORS + Pydantic)]
   |-- /api/assistant/*       -> AI Service (Gemini + TF-IDF RAG + Weather Tool)
   |-- /api/diagnosis/*       -> Multimodal Gemini or Honest Fallback
   |-- /api/recommendations/* -> Bihar Agronomic Rules + Weather Context
   |-- /api/weather           -> Open-Meteo Live API (15m TTL Cache)
   |-- /api/markets/*         -> AGMARKNET (data.gov.in) + SQLite Cache
   |-- /api/schemes & /knowledge -> Curated Bihar/Central Reference Data
   '-- SQLAlchemy ORM         -> SQLite (dev) / PostgreSQL (prod)
```

## 9. AI Decision-Making Workflow
1. Retrieve top matching Bihar agronomy snippets via TF-IDF cosine similarity (`RAG_MIN_SCORE` threshold).
2. Run deterministic domain tools (e.g., `weather_tool`) when relevant.
3. Check if farmer context is incomplete and generate clarifying follow-up questions.
4. Send grounded context + recent turns to Gemini API (with timeout & retries); if `GEMINI_API_KEY` is absent, return an explicitly labelled reference-grounded fallback.

## 10. Database Architecture
12 normalized SQLAlchemy tables in `backend/app/models/entities.py`:
`users`, `farmer_profiles`, `farms`, `crops`, `farming_sessions`, `conversations`, `messages`, `crop_diagnoses`, `recommendations`, `saved_articles`, `cached_market_records`, `user_preferences`.

## 11. API Documentation
Interactive OpenAPI docs available at `http://localhost:8000/docs`:
- Auth: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`
- Farmer: `GET/PUT /api/farmer/profile`, `GET/PUT /api/farmer/preferences`
- Assistant: `POST /api/assistant/chat`, `GET /api/assistant/conversations`, `GET/DELETE /api/assistant/conversations/{id}`, `GET /api/assistant/suggestions`, `POST /api/assistant/voice/tts`
- Diagnosis: `POST /api/diagnosis/analyze`, `GET /api/diagnosis/history`
- Recommendations: `POST /api/recommendations/generate`, `GET /api/recommendations`, `POST /api/recommendations/save`, `DELETE /api/recommendations/{id}`
- External/Ref: `GET /api/weather`, `GET /api/markets`, `GET /api/markets/prices`, `GET /api/schemes`, `GET /api/schemes/{id}`, `GET /api/knowledge`, `GET /api/knowledge/{id}`, `POST /api/knowledge/save`, `GET /health`, `GET /api/status`

## 12. Installation Instructions
```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

## 13. Environment Variables
Copy `.env.example` to `backend/.env` and configure:
- `GEMINI_API_KEY` (optional; enables live Gemini chat and multimodal diagnosis; default model `gemini-3.8-flash`)
- `AGMARKNET_API_KEY` and `MARKET_MODE=agmarknet` (optional; enables live `data.gov.in` mandi prices)
- `WEATHER_MODE=open-meteo` (enabled by default; free live weather)
- `SECRET_KEY` (set a strong random string in production)

## 14. Local Development Instructions
```powershell
# Terminal 1: Backend
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```
Open `http://localhost:5173/`.

## 15. Testing Instructions
```powershell
# Automated Backend & DB Integration Suite
backend\.venv\Scripts\python.exe tests\test_api.py

# Frontend TypeScript + Production Build Check
cd frontend
npm run build
```

## 16. Offline Capabilities & Limitations
- **Works Offline (after first load):** App shell (Service Worker), cached weather/market snapshots, cached Knowledge Centre articles, chat input drafts, and queued profile/recommendation saves (synced automatically on reconnect).
- **Requires Internet:** Live Gemini AI chat, crop photo upload/analysis, live Open-Meteo weather, and live AGMARKNET mandi feeds.

## 17. Security Considerations
- Backend-only API keys (`GEMINI_API_KEY`, `AGMARKNET_API_KEY`), salted PBKDF2-HMAC-SHA256 password hashing, HMAC-signed session tokens with logout revocation, sliding-window rate limiting, strict image upload size/type checks, and CORS restrictions.

## 18. Assumptions & Limitations
- Bhojpuri and Maithili UI/prompt support is partial/beta and requires native-speaker review before full production rollout.
- Bihar repealed the APMC Act in 2006, so official AGMARKNET mandi coverage in Bihar is sparse.
- Without `GEMINI_API_KEY`, the AI Assistant and Crop Diagnosis operate in honest fallback mode and do not perform live multimodal inference.

## 19. Screenshots
*(Add screenshots from local or demo deployment here before final hackathon submission.)*

## 20. Future Improvements
- Add ONNX Runtime Web (`onnxruntime-web`) for 100% offline on-device leaf disease classification.
- Integrate BHASHINI / Sarvam AI server-side speech recognition for rural Bhojpuri, Maithili, and Magahi voice audio.
- Add PostgreSQL + Alembic migrations for cloud deployment.
