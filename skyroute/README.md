# SkyRoute — Platformă de Booking Zboruri
Proiect full-stack: Svelte + FastAPI + SQLite

## Pornire rapidă

### PowerShell 1 — Backend
```
cd skyroute\backend
py -3.12 -m pip install -r requirements.txt
py -3.12 -m uvicorn main:app --reload
```

### PowerShell 2 — Frontend
```
cd skyroute\frontend
npm install
npm run dev
```

Deschide: http://localhost:5173
Docs API: http://127.0.0.1:8000/docs

## Cont admin implicit
Email:  admin@skyroute.ro
Parolă: admin1234
(disponibil după ce accesezi POST /seed)

## Configurare email Gmail (opțional)
Creează fișierul backend/.env:
GMAIL_USER=adresa_ta@gmail.com
GMAIL_PASS=app_password_gmail
FRONTEND_URL=http://localhost:5173

## Tehnologii
- Frontend: Svelte 4, Vite 5
- Backend:  FastAPI, SQLAlchemy ORM, Pydantic v2
- Baza de date: SQLite
- Auth: JWT (python-jose), bcrypt (passlib)
- Email: Gmail SMTP
