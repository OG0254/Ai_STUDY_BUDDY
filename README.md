# AI Study Buddy (Pro) — Dockerized + Auth + Polished UI

## Features
- Hugging Face-powered flashcard generation
- JWT Auth (register/login)
- Save & load personal flashcards
- MySQL database (via Docker)
- Adminer DB UI (http://localhost:8080)
- Minimal, sleek, utilitarian UI with flip cards

## Quick Start (Docker)
```bash
cp .env.example .env   # add your HF token + secret key
docker compose up --build
```
Backend: http://127.0.0.1:5000  
Adminer:  http://127.0.0.1:8080 (system: MySQL, server: db, user: study, pass: study_pw, db: studybuddy)

Open `frontend/index.html` in your browser (served as static file locally).

## Manual Run (no Docker)
```bash
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
export DB_HOST=localhost DB_USER=study DB_PASS=study_pw DB_NAME=studybuddy
export HF_TOKEN=... SECRET_KEY=...
python backend/app.py
```

## API
- POST `/api/auth/register` {email, password}
- POST `/api/auth/login` {email, password} → {token}
- POST `/api/flashcards/generate` {notes}
- POST `/api/flashcards/save` (Bearer token) {cards:[{question,answer}]}
- GET  `/api/flashcards/list` (Bearer token)

## Database
Tables:
- users(id, email, password_hash, created_at)
- flashcards(id, user_id, question, answer, created_at)
