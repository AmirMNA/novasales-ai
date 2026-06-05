# NovaSales AI — Deployment Guide

## One-Click Deploy

### Option A: Render (Backend + Frontend on same service)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

### Option B: Vercel (Frontend) + Render (Backend) + Neon (Database)

**1. Database — Neon**
- Go to https://console.neon.tech
- Create a free Postgres database
- Copy the connection string

**2. Backend — Render**
- Go to https://dashboard.render.com/new/web
- Connect `AmirMNA/novasales-ai`
- Root directory: `backend/`
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Add env vars:
  - `SECRET_KEY` (generate one)
  - `DATABASE_URL` (paste from Neon)

**3. Frontend — Vercel**
- Go to https://vercel.com/new
- Import `AmirMNA/novasales-ai`
- Root directory: `frontend/`
- Build command: `npm run build`
- Output: `dist`
- Env var: `VITE_API_URL=https://your-render-app.onrender.com/api`

**4. Connect them**
- Vercel auto-deploys on push
- Update `VITE_API_URL` in Vercel dashboard to point at your Render URL

## Local Dev
```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Project Structure
```
novasales-ai/
├── agents/          # AI prompts + orchestrator
├── backend/         # FastAPI app
│   ├── app/         # Main application code
│   └── scripts/     # Database scripts
├── frontend/        # React + Vite SPA
│   └── src/         # Source code
```