from fastapi import FastAPI, HTTPException, Depends, Query, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date
import os
import smtplib
from email.message import EmailMessage
import models, schemas, crud
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SkyRoute API",
    description="REST API pentru platforma de booking zboruri SkyRoute",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── AUTH ─────────────────────────────────────────────────

def get_current_user(authorization: str | None = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Trebuie să fii autentificat")
    token = authorization.removeprefix("Bearer ").strip()
    user = crud.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Sesiune invalidă sau expirată")
    return user


def send_confirmation_email(to_email: str, code: str):
    smtp_email = os.getenv("SMTP_EMAIL")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not smtp_email or not smtp_password:
        raise HTTPException(
            status_code=500,
            detail="SMTP_EMAIL si SMTP_PASSWORD nu sunt setate in PowerShell",
        )

    msg = EmailMessage()
    msg["Subject"] = "Cod confirmare SkyRoute"
    msg["From"] = smtp_email
    msg["To"] = to_email
    msg.set_content(
        f"Salut!\n\nCodul tau de confirmare SkyRoute este: {code}\n\nIntrodu acest cod in pagina de confirmare cont."
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(smtp_email, smtp_password)
            smtp.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:
        raise HTTPException(
            status_code=500,
            detail=f"SMTP ERROR: {e}",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Emailul nu a putut fi trimis: {exc}",
        )

@app.post("/auth/register", tags=["Auth"])
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, str(data.email))
    if existing:
        raise HTTPException(status_code=400, detail="Există deja un cont cu acest email")
    user = crud.create_user(db, data)
    send_confirmation_email(user.email, user.confirmation_code)
    return {
        "message": "Cont creat. Codul de confirmare a fost trimis pe email.",
        "email": user.email,
    }


@app.post("/auth/confirm", response_model=schemas.UserOut, tags=["Auth"])
def confirm_account(data: schemas.UserConfirm, db: Session = Depends(get_db)):
    user = crud.confirm_user(db, str(data.email), data.code)
    if not user:
        raise HTTPException(status_code=400, detail="Cod de confirmare invalid")
    return user


@app.post("/auth/login", response_model=schemas.AuthOut, tags=["Auth"])
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, str(data.email), data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Email sau parolă incorectă")
    if not user.is_confirmed:
        raise HTTPException(status_code=403, detail="Contul trebuie confirmat înainte de autentificare")
    token = crud.create_auth_token(db, user)
    return {"token": token, "user": user}


@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def me(user: models.User = Depends(get_current_user)):
    return user


# ── FLIGHTS ──────────────────────────────────────────────

@app.get("/flights", response_model=list[schemas.FlightOut], tags=["Flights"])
def search_flights(
    origin: str = Query(..., description="Codul IATA al aeroportului de plecare (ex: OTP)"),
    destination: str = Query(..., description="Codul IATA al aeroportului de destinație (ex: LHR)"),
    departure_date: date = Query(..., description="Data plecării (YYYY-MM-DD)"),
    passengers: int = Query(1, ge=1, le=9),
    cabin_class: Optional[str] = Query("economy", enum=["economy", "business", "first"]),
    db: Session = Depends(get_db),
):
    """Caută zboruri disponibile pe o rută și dată specifică."""
    return crud.search_flights(db, origin.upper(), destination.upper(), departure_date, passengers, cabin_class)


@app.get("/flights/{flight_id}", response_model=schemas.FlightOut, tags=["Flights"])
def get_flight(flight_id: int, db: Session = Depends(get_db)):
    """Returnează detaliile unui zbor după ID."""
    flight = crud.get_flight(db, flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Zborul nu a fost găsit")
    return flight


@app.get("/airports", response_model=list[schemas.AirportOut], tags=["Airports"])
def list_airports(q: Optional[str] = Query(None, description="Filtrare după nume sau cod"), db: Session = Depends(get_db)):
    """Listează toate aeroporturile, opțional filtrate."""
    return crud.get_airports(db, q)


# ── BOOKINGS ─────────────────────────────────────────────

@app.post("/bookings", response_model=schemas.BookingOut, status_code=201, tags=["Bookings"])
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(get_db)):
    """Creează o rezervare nouă pentru un zbor."""
    flight = crud.get_flight(db, booking.flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Zborul nu există")
    if flight.seats_available < booking.passengers:
        raise HTTPException(status_code=400, detail="Nu sunt suficiente locuri disponibile")
    return crud.create_booking(db, booking)


@app.get("/bookings/{booking_ref}", response_model=schemas.BookingOut, tags=["Bookings"])
def get_booking(booking_ref: str, db: Session = Depends(get_db)):
    """Returnează detaliile unei rezervări după referință."""
    booking = crud.get_booking_by_ref(db, booking_ref.upper())
    if not booking:
        raise HTTPException(status_code=404, detail="Rezervarea nu a fost găsită")
    return booking


@app.delete("/bookings/{booking_ref}", tags=["Bookings"])
def cancel_booking(booking_ref: str, db: Session = Depends(get_db)):
    """Anulează o rezervare existentă."""
    success = crud.cancel_booking(db, booking_ref.upper())
    if not success:
        raise HTTPException(status_code=404, detail="Rezervarea nu a fost găsită")
    return {"message": f"Rezervarea {booking_ref.upper()} a fost anulată cu succes"}


# ── SEED ─────────────────────────────────────────────────

@app.post("/seed", tags=["Admin"])
def seed_database(db: Session = Depends(get_db)):
    """Populează baza de date cu date demo. Rulați o singură dată."""
    crud.seed_data(db)
    return {"message": "Baza de date a fost populată cu succes"}


@app.get("/", tags=["Root"])
def root():
    return {
        "app": "SkyRoute API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }
