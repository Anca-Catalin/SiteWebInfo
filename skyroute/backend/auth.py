import os, secrets, smtplib
from pathlib import Path
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import models
from database import SessionLocal

# Încarcă automat backend/.env indiferent de folderul din care pornești serverul
load_dotenv(Path(__file__).resolve().parent / ".env")

SECRET_KEY        = os.getenv("SECRET_KEY", "skyroute-secret-schimba-productie")
ALGORITHM         = "HS256"
TOKEN_EXPIRE_HOURS= 24 * 7
GMAIL_USER        = os.getenv("GMAIL_USER", "")
GMAIL_PASS        = os.getenv("GMAIL_PASS", "")
FRONTEND_URL      = os.getenv("FRONTEND_URL", "http://localhost:5173")

pwd_context    = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme  = HTTPBearer(auto_error=False)

def hash_password(p):   return pwd_context.hash(p)
def verify_password(p, h): return pwd_context.verify(p, h)

def create_token(user_id: int) -> str:
    exp = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    return jwt.encode({"sub": str(user_id), "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> int:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalid sau expirat")

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    if not creds:
        raise HTTPException(status_code=401, detail="Autentificare necesară")
    uid  = decode_token(creds.credentials)
    user = db.query(models.User).filter(models.User.id == uid).first()
    if not user:
        raise HTTPException(status_code=401, detail="Utilizator negăsit")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Contul a fost blocat")
    return user

def get_current_verified_user(user: models.User = Depends(get_current_user)):
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Confirmă emailul mai întâi")
    return user

def get_admin_user(user: models.User = Depends(get_current_verified_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Acces restricționat — doar administratori")
    return user

# ── EMAIL ─────────────────────────────────────────────────
def send_email(to, subject, html):
    if not GMAIL_USER or not GMAIL_PASS:
        print(f"[EMAIL MOCK] To:{to} | {subject}"); return
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"SkyRoute <{GMAIL_USER}>"
    msg["To"]      = to
    msg.attach(MIMEText(html, "html"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(GMAIL_USER, GMAIL_PASS)
        s.sendmail(GMAIL_USER, to, msg.as_string())

def send_verification_email(to, full_name, token):
    link = f"{FRONTEND_URL}?token={token}"
    html = f"""<div style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;background:#0a1628;color:#fff;padding:2rem;border-radius:12px">
      <h1 style="color:#f59e0b">SkyRoute ✈</h1>
      <h2>Bună, {full_name}!</h2>
      <p style="color:#94a3b8">Apasă butonul de mai jos pentru a-ți confirma adresa de email.</p>
      <a href="{link}" style="display:inline-block;margin:1.5rem 0;background:#f59e0b;color:#0a1628;padding:.75rem 2rem;border-radius:8px;text-decoration:none;font-weight:700">Confirmă contul</a>
      <p style="color:#64748b;font-size:.8rem">Sau copiază: {link}</p>
    </div>"""
    send_email(to, "Confirmă-ți contul SkyRoute", html)

def send_booking_confirmation_email(to, name, booking):
    html = f"""<div style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;background:#0a1628;color:#fff;padding:2rem;border-radius:12px">
      <h1 style="color:#f59e0b">SkyRoute ✈</h1>
      <h2>Rezervare confirmată, {name}!</h2>
      <div style="background:rgba(255,255,255,.05);border-radius:8px;padding:1.25rem;margin:1rem 0">
        <p style="color:#f59e0b;font-size:1.5rem;font-weight:800;margin:0">{booking.reference}</p>
        <p style="color:#94a3b8;font-size:.8rem;margin:.25rem 0 0">Referința rezervării</p>
      </div>
      <table style="width:100%;font-size:.88rem">
        <tr><td style="color:#94a3b8;padding:.4rem 0">Zbor</td><td>{booking.flight.airline} {booking.flight.flight_number}</td></tr>
        <tr><td style="color:#94a3b8;padding:.4rem 0">Rută</td><td>{booking.flight.origin_airport.city} → {booking.flight.destination_airport.city}</td></tr>
        <tr><td style="color:#94a3b8;padding:.4rem 0">Data</td><td>{booking.flight.departure_date}</td></tr>
        <tr><td style="color:#94a3b8;padding:.4rem 0">Orar</td><td>{booking.flight.departure_time} → {booking.flight.arrival_time}</td></tr>
        <tr><td style="color:#94a3b8;padding:.4rem 0">Total</td><td style="color:#f59e0b;font-weight:700">€{booking.total_price:.2f}</td></tr>
      </table>
    </div>"""
    send_email(to, f"Confirmare rezervare {booking.reference} — SkyRoute", html)
