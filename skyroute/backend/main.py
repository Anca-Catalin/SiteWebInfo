from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date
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
