import secrets
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

import models, schemas, crud
from database import SessionLocal, engine
from auth import (
    hash_password, verify_password, create_token,
    get_current_user, get_current_verified_user, get_admin_user,
    send_verification_email, send_booking_confirmation_email, get_db,
)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="SkyRoute API", version="3.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)


# ── AUTH ──────────────────────────────────────────────────

@app.post("/auth/register", response_model=schemas.UserOut, status_code=201, tags=["Auth"])
def register(data: schemas.UserRegister, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(400, "Există deja un cont cu acest email")
    token = secrets.token_urlsafe(32)
    user  = models.User(
        email=data.email, hashed_password=hash_password(data.password),
        full_name=data.full_name, verify_token=token,
    )
    db.add(user); db.commit(); db.refresh(user)
    try: send_verification_email(user.email, user.full_name, token)
    except Exception as e: print(f"Email error: {e}")
    return user

@app.api_route("/auth/verify", methods=["GET", "POST"], tags=["Auth"])
def verify_email(token: str = Query(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.verify_token == token).first()
    if not user:
        raise HTTPException(400, "Token invalid sau deja folosit")
    user.is_verified = True; user.verify_token = None; db.commit()
    return {"message": "Contul a fost confirmat! Te poți autentifica acum."}

@app.post("/auth/login", response_model=schemas.TokenOut, tags=["Auth"])
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(401, "Email sau parolă incorectă")
    if not user.is_verified:
        raise HTTPException(403, "Confirmă-ți emailul înainte de autentificare")
    if not user.is_active:
        raise HTTPException(403, "Contul tău a fost blocat")
    return {"access_token": create_token(user.id), "user": user}

@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def me(user: models.User = Depends(get_current_verified_user)):
    return user


# ── FLIGHTS (public) ──────────────────────────────────────

@app.get("/flights", response_model=list[schemas.FlightOut], tags=["Flights"])
def search_flights(
    origin: str = Query(...), destination: str = Query(...),
    departure_date: date = Query(...), passengers: int = Query(1, ge=1, le=9),
    cabin_class: Optional[str] = Query("economy", enum=["economy","business","first"]),
    db: Session = Depends(get_db),
):
    return crud.search_flights(db, origin.upper(), destination.upper(), departure_date, passengers, cabin_class)

@app.get("/flights/{flight_id}", response_model=schemas.FlightOut, tags=["Flights"])
def get_flight(flight_id: int, db: Session = Depends(get_db)):
    f = crud.get_flight(db, flight_id)
    if not f: raise HTTPException(404, "Zborul nu a fost găsit")
    return f

@app.get("/airports", response_model=list[schemas.AirportOut], tags=["Airports"])
def list_airports(q: Optional[str] = Query(None), db: Session = Depends(get_db)):
    return crud.get_airports(db, q)


# ── BOOKINGS (utilizator) ────────────────────────────────

@app.post("/bookings", response_model=schemas.BookingOut, status_code=201, tags=["Bookings"])
def create_booking(
    booking: schemas.BookingCreate, db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_verified_user),
):
    flight = crud.get_flight(db, booking.flight_id)
    if not flight: raise HTTPException(404, "Zborul nu există")
    if flight.seats_available < booking.passengers:
        raise HTTPException(400, "Nu sunt suficiente locuri")
    b = crud.create_booking(db, booking, user_id=current_user.id)
    try: send_booking_confirmation_email(current_user.email, current_user.full_name, b)
    except Exception as e: print(f"Email error: {e}")
    return b

@app.get("/bookings/my", response_model=list[schemas.BookingOut], tags=["Bookings"])
def my_bookings(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_verified_user)):
    return db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id,
        models.Booking.is_cancelled == False,
    ).all()

@app.get("/bookings/{booking_ref}", response_model=schemas.BookingOut, tags=["Bookings"])
def get_booking(booking_ref: str, db: Session = Depends(get_db)):
    b = crud.get_booking_by_ref(db, booking_ref.upper())
    if not b: raise HTTPException(404, "Rezervarea nu a fost găsită")
    return b

@app.delete("/bookings/{booking_ref}", tags=["Bookings"])
def cancel_booking(
    booking_ref: str, db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_verified_user),
):
    b = crud.get_booking_by_ref(db, booking_ref.upper())
    if not b: raise HTTPException(404, "Rezervarea nu a fost găsită")
    if b.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(403, "Nu ai permisiunea")
    crud.cancel_booking(db, booking_ref.upper())
    return {"message": f"Rezervarea {booking_ref.upper()} anulată"}


# ── ADMIN — STATISTICI ────────────────────────────────────

@app.get("/admin/stats", response_model=schemas.StatsOut, tags=["Admin"])
def admin_stats(db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    from sqlalchemy import func as sqlfunc
    total_b     = db.query(models.Booking).count()
    active_b    = db.query(models.Booking).filter(models.Booking.is_cancelled == False).count()
    cancelled_b = total_b - active_b
    revenue     = db.query(sqlfunc.sum(models.Booking.total_price)).filter(models.Booking.is_cancelled == False).scalar() or 0
    return schemas.StatsOut(
        total_bookings=total_b, active_bookings=active_b, cancelled_bookings=cancelled_b,
        total_revenue=round(revenue, 2),
        total_users=db.query(models.User).count(),
        verified_users=db.query(models.User).filter(models.User.is_verified == True).count(),
        total_flights=db.query(models.Flight).count(),
        total_airports=db.query(models.Airport).count(),
    )


# ── ADMIN — UTILIZATORI ───────────────────────────────────

@app.get("/admin/users", response_model=list[schemas.UserOut], tags=["Admin"])
def admin_list_users(db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    return db.query(models.User).order_by(models.User.id).all()

@app.patch("/admin/users/{user_id}/role", response_model=schemas.UserOut, tags=["Admin"])
def admin_set_role(
    user_id: int, data: schemas.UserUpdateRole,
    db: Session = Depends(get_db), admin: models.User = Depends(get_admin_user),
):
    if user_id == admin.id: raise HTTPException(400, "Nu îți poți schimba propriul rol")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user: raise HTTPException(404, "Utilizatorul nu există")
    user.role = data.role; db.commit(); db.refresh(user)
    return user

@app.patch("/admin/users/{user_id}/active", response_model=schemas.UserOut, tags=["Admin"])
def admin_set_active(
    user_id: int, data: schemas.UserUpdateActive,
    db: Session = Depends(get_db), admin: models.User = Depends(get_admin_user),
):
    if user_id == admin.id: raise HTTPException(400, "Nu te poți bloca pe tine însuți")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user: raise HTTPException(404, "Utilizatorul nu există")
    user.is_active = data.is_active; db.commit(); db.refresh(user)
    return user


# ── ADMIN — REZERVĂRI ─────────────────────────────────────

@app.get("/admin/bookings", response_model=list[schemas.BookingOut], tags=["Admin"])
def admin_list_bookings(db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    return db.query(models.Booking).order_by(models.Booking.created_at.desc()).limit(200).all()

@app.delete("/admin/bookings/{ref}", tags=["Admin"])
def admin_cancel_booking(ref: str, db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    if not crud.cancel_booking(db, ref.upper()):
        raise HTTPException(404, "Rezervarea nu există")
    return {"message": f"Rezervarea {ref.upper()} anulată de admin"}


# ── ADMIN — ZBORURI ───────────────────────────────────────

@app.post("/admin/flights", response_model=schemas.FlightOut, status_code=201, tags=["Admin"])
def admin_create_flight(data: schemas.FlightCreate, db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    f = models.Flight(**data.model_dump())
    db.add(f); db.commit(); db.refresh(f)
    return f

@app.patch("/admin/flights/{flight_id}", response_model=schemas.FlightOut, tags=["Admin"])
def admin_update_flight(
    flight_id: int, data: schemas.FlightUpdate,
    db: Session = Depends(get_db), _: models.User = Depends(get_admin_user),
):
    f = crud.get_flight(db, flight_id)
    if not f: raise HTTPException(404, "Zborul nu există")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(f, k, v)
    db.commit(); db.refresh(f)
    return f

@app.delete("/admin/flights/{flight_id}", tags=["Admin"])
def admin_delete_flight(flight_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    f = crud.get_flight(db, flight_id)
    if not f: raise HTTPException(404, "Zborul nu există")
    db.delete(f); db.commit()
    return {"message": "Zborul a fost șters"}


# ── ADMIN — AEROPORTURI ───────────────────────────────────

@app.post("/admin/airports", response_model=schemas.AirportOut, status_code=201, tags=["Admin"])
def admin_create_airport(data: schemas.AirportCreate, db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    if db.query(models.Airport).filter(models.Airport.code == data.code.upper()).first():
        raise HTTPException(400, f"Aeroportul {data.code.upper()} există deja")
    a = models.Airport(code=data.code.upper(), name=data.name, city=data.city, country=data.country)
    db.add(a); db.commit(); db.refresh(a)
    return a

@app.patch("/admin/airports/{airport_id}", response_model=schemas.AirportOut, tags=["Admin"])
def admin_update_airport(
    airport_id: int, data: schemas.AirportUpdate,
    db: Session = Depends(get_db), _: models.User = Depends(get_admin_user),
):
    a = db.query(models.Airport).filter(models.Airport.id == airport_id).first()
    if not a: raise HTTPException(404, "Aeroportul nu există")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(a, k, v)
    db.commit(); db.refresh(a)
    return a

@app.delete("/admin/airports/{airport_id}", tags=["Admin"])
def admin_delete_airport(airport_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    a = db.query(models.Airport).filter(models.Airport.id == airport_id).first()
    if not a: raise HTTPException(404, "Aeroportul nu există")
    db.delete(a); db.commit()
    return {"message": "Aeroportul a fost șters"}


# ── SEED / ROOT ───────────────────────────────────────────

@app.post("/seed", tags=["Admin"])
def seed_database(db: Session = Depends(get_db)):
    crud.seed_data(db)
    # Creează cont admin implicit dacă nu există
    if not db.query(models.User).filter(models.User.email == "admin@skyroute.ro").first():
        admin = models.User(
            email="admin@skyroute.ro",
            hashed_password=hash_password("admin1234"),
            full_name="Administrator",
            is_verified=True,
            role="admin",
        )
        db.add(admin); db.commit()
    return {"message": "Seed complet. Admin: admin@skyroute.ro / admin1234"}

@app.get("/", tags=["Root"])
def root():
    return {"app": "SkyRoute API", "version": "3.0.0", "docs": "/docs"}


# ── ADMIN — GET ALL FLIGHTS ───────────────────────────────

@app.get("/admin/flights", response_model=list[schemas.FlightOut], tags=["Admin"])
def admin_list_flights(db: Session = Depends(get_db), _: models.User = Depends(get_admin_user)):
    """Returnează toate zborurile (admin)."""
    from datetime import date as dt
    return db.query(models.Flight).filter(
        models.Flight.departure_date >= dt.today()
    ).order_by(models.Flight.departure_date).limit(200).all()
