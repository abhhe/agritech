# Kisan Saathi AI — Hackathon Demo Guide

**Theme:** AgriTech Bihar — Empowering Farmers Through Technology  
**Stack:** React 19 + TypeScript + Vite + Tailwind CSS + IndexedDB PWA (Frontend) | FastAPI + SQLAlchemy + SQLite (Backend)

---

## 1. Quick Start (Local Demo)

### Backend (Port 8000)
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend (Port 5173)
```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Open **http://127.0.0.1:5173** in Chrome/Edge.

---

## 2. Honest Environment Configuration

Kisan Saathi AI **never fabricates live external data** when credentials are missing:

| Integration | Default (No API Keys) | Live Mode Configuration |
|---|---|---|
| **Weather** | **Live** via Open-Meteo (`WEATHER_MODE=open-meteo`, no key required) | Active by default for all 38 Bihar districts |
| **AI Assistant & Crop Diagnosis** | Verified **Reference Fallback** (grounded Bihar agricultural guidance + KVK referral) | Set `GEMINI_API_KEY` in `backend/.env` |
| **Mandi Prices** | Honest **Unavailable** state + optional **Show Sample Demo Data** toggle | Set `AGMARKNET_API_KEY` (data.gov.in) and `MARKET_MODE=agmarknet` in `backend/.env` |

> **Note:** Never commit `backend/.env` or expose API keys in `frontend/`.

---

## 3. Recommended 5-Minute Judge Demo Flow

1. **Bilingual Landing & Accessibility (`/`)**
   - Toggle language between **Hindi (`हिन्दी`)** and **English** in the top navigation bar; `document.documentElement.lang` updates dynamically.
   - Keyboard-navigate using `Tab` to verify focus rings and skip-to-content / accessible form controls.
2. **District Weather & Farming Advisories (`/weather`)**
   - Select any Bihar district (e.g., **Patna**, **Gaya**, **Muzaffarpur**, **Bhagalpur**).
   - Show live Open-Meteo temperature, 7-day forecast, and crop-safe spraying/irrigation advisories.
3. **AI Farming Assistant (`/assistant`)**
   - Ask a question in Hindi or English (e.g., `"धान के पत्ते पीले क्यों हो रहे हैं?"` or `"बिहार में गेहूं की पहली सिंचाई कब करें?"`).
   - Point out the grounded response, follow-up suggestions, browser **Listen** (TTS) / **Speak** (STT) controls, and honest fallback indicator when `GEMINI_API_KEY` is unset.
4. **Crop Disease Diagnosis (`/diagnosis`)**
   - Upload a leaf photo (`.jpg`/`.png`/`.webp`, max 5 MB; backend validates magic bytes and rejects spoofed files with HTTP `400`).
   - Show safe immediate actions, uncertainty notice, and KVK expert confirmation prompt.
5. **Mandi Prices & Bihar APMC Context (`/mandi`)**
   - Show the honest unavailable state when `AGMARKNET_API_KEY` is unset (including the note on Bihar's 2006 APMC repeal).
   - Click **Show Sample Demo Data** to preview normalized modal/min/max price cards, clearly labeled as sample data.
6. **Smart Crop Advice, Government Schemes & Offline Knowledge (`/recommendations`, `/schemes`, `/knowledge`)**
   - Generate personalized crop recommendations by district, soil type, irrigation source, and land area.
   - Browse Bihar & Central schemes (PM-KISAN, Bihar Diesel Subsidy, PMFBY, KCC) and offline-cached guides.
7. **Farmer Profile & Security (`/profile`, `/settings`)**
   - Register/sign in to persist farm profile, saved recommendations, and diagnosis history across sessions.
   - Logout revokes the active HMAC session token in SQLite (`RevokedToken` table).
