import random
import string
from datetime import date, timedelta
from sqlalchemy.orm import Session, aliased
import models, schemas


# ── AIRPORTS ─────────────────────────────────────────────

def get_airports(db: Session, q: str = None):
    query = db.query(models.Airport)
    if q:
        q = q.lower()
        query = query.filter(
            models.Airport.code.ilike(f"%{q}%") |
            models.Airport.city.ilike(f"%{q}%") |
            models.Airport.name.ilike(f"%{q}%")
        )
    return query.all()


# ── FLIGHTS ──────────────────────────────────────────────

def search_flights(db: Session, origin: str, destination: str,
                   departure_date: date, passengers: int, cabin_class: str):
    # Aliasuri separate pentru origine și destinație — rezolvă "ambiguous column name"
    OriginAirport = aliased(models.Airport, name="origin_airport")
    DestAirport   = aliased(models.Airport, name="dest_airport")

    return (
        db.query(models.Flight)
        .join(OriginAirport, models.Flight.origin_id == OriginAirport.id)
        .join(DestAirport,   models.Flight.destination_id == DestAirport.id)
        .filter(
            OriginAirport.code == origin,
            DestAirport.code   == destination,
            models.Flight.departure_date    == departure_date,
            models.Flight.seats_available   >= passengers,
        )
        .all()
    )


def get_flight(db: Session, flight_id: int):
    return db.query(models.Flight).filter(models.Flight.id == flight_id).first()


# ── BOOKINGS ─────────────────────────────────────────────

def _generate_ref(db: Session) -> str:
    while True:
        ref = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        if not db.query(models.Booking).filter(models.Booking.reference == ref).first():
            return ref


def create_booking(db: Session, data: schemas.BookingCreate):
    flight = get_flight(db, data.flight_id)
    price_map = {
        "economy":  flight.price_economy,
        "business": flight.price_business,
        "first":    flight.price_first,
    }
    unit_price  = price_map.get(data.cabin_class, flight.price_economy)
    total_price = round(unit_price * data.passengers, 2)

    booking = models.Booking(
        reference=      _generate_ref(db),
        flight_id=      data.flight_id,
        passenger_name= data.passenger_name,
        passenger_email=data.passenger_email,
        passengers=     data.passengers,
        cabin_class=    data.cabin_class,
        total_price=    total_price,
    )
    flight.seats_available -= data.passengers

    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_booking_by_ref(db: Session, ref: str):
    return db.query(models.Booking).filter(
        models.Booking.reference == ref,
        models.Booking.is_cancelled == False,
    ).first()


def cancel_booking(db: Session, ref: str) -> bool:
    booking = db.query(models.Booking).filter(models.Booking.reference == ref).first()
    if not booking:
        return False
    booking.is_cancelled = True
    booking.flight.seats_available += booking.passengers
    db.commit()
    return True


# ── SEED ─────────────────────────────────────────────────

def seed_data(db: Session):
    if db.query(models.Airport).count() > 0:
        return  # deja populat

    airports_data = [
        ("OTP", "Aeroportul Henri Coandă",     "București",    "România"),
        ("CLJ", "Aeroportul Cluj-Napoca",       "Cluj-Napoca",  "România"),
        ("TSR", "Aeroportul Timișoara",         "Timișoara",    "România"),
        ("IAS", "Aeroportul Iași",              "Iași",         "România"),
        ("LHR", "Heathrow Airport",             "Londra",       "Marea Britanie"),
        ("CDG", "Charles de Gaulle Airport",    "Paris",        "Franța"),
        ("FCO", "Aeroporto di Fiumicino",       "Roma",         "Italia"),
        ("BCN", "El Prat Airport",              "Barcelona",    "Spania"),
        ("AMS", "Amsterdam Schiphol",           "Amsterdam",    "Olanda"),
        ("BER", "Berlin Brandenburg Airport",   "Berlin",       "Germania"),
        ("VIE", "Vienna International Airport", "Viena",        "Austria"),
        ("MAD", "Adolfo Suárez Madrid–Barajas", "Madrid",       "Spania"),
    ]
    airports = {}
    for code, name, city, country in airports_data:
        a = models.Airport(code=code, name=name, city=city, country=country)
        db.add(a)
        db.flush()
        airports[code] = a

    flights_data = [
        # (airline, flight_no, orig, dest, dep, arr, dur_min, eco, biz, first, stops)
        ("Wizz Air",       "W6 4101", "OTP", "LHR", "06:15", "09:35", 200, 89,  249, 399, 0),
        ("Ryanair",        "FR 4821", "OTP", "LHR", "11:40", "15:05", 205, 97,  265, 0,   0),
        ("TAROM",          "RO 215",  "OTP", "LHR", "08:30", "12:40", 250, 115, 310, 490, 1),
        ("British Airways","BA 885",  "OTP", "LHR", "15:55", "19:10", 195, 189, 420, 720, 0),
        ("Wizz Air",       "W6 3302", "OTP", "CDG", "07:00", "09:55", 175, 74,  210, 0,   0),
        ("Air France",     "AF 1284", "OTP", "CDG", "13:10", "16:05", 175, 142, 380, 640, 0),
        ("Ryanair",        "FR 9012", "OTP", "CDG", "18:25", "21:20", 175, 82,  230, 0,   0),
        ("Wizz Air",       "W6 2211", "OTP", "FCO", "06:45", "09:15", 150, 69,  195, 0,   0),
        ("ITA Airways",    "AZ 720",  "OTP", "FCO", "10:30", "13:00", 150, 128, 320, 510, 0),
        ("Wizz Air",       "W6 7811", "CLJ", "BCN", "09:15", "12:25", 190, 112, 290, 0,   0),
        ("KLM",            "KL 1945", "OTP", "AMS", "08:00", "11:05", 185, 95,  280, 490, 0),
        ("Wizz Air",       "W6 5522", "OTP", "AMS", "06:00", "09:10", 190, 88,  245, 0,   0),
        ("Wizz Air",       "W6 6631", "TSR", "BER", "07:30", "09:50", 140, 81,  220, 0,   0),
        ("Lufthansa",      "LH 1422", "TSR", "BER", "11:05", "13:30", 145, 167, 410, 680, 0),
    ]

    today = date.today()
    # generăm zboruri pentru 30 de zile
    for days_ahead in range(1, 31):
        flight_date = today + timedelta(days=days_ahead)
        for airline, fn, orig, dest, dep, arr, dur, eco, biz, first, stops in flights_data:
            if first == 0:
                first = round(eco * 4.2, 2)
            db.add(models.Flight(
                flight_number=    fn,
                airline=          airline,
                origin_id=        airports[orig].id,
                destination_id=   airports[dest].id,
                departure_time=   dep,
                arrival_time=     arr,
                duration_minutes= dur,
                departure_date=   flight_date,
                price_economy=    round(eco * (1 + random.uniform(-0.05, 0.15)), 2),
                price_business=   round(biz * (1 + random.uniform(-0.05, 0.1)),  2),
                price_first=      round(first * (1 + random.uniform(-0.03, 0.08)), 2),
                seats_available=  random.randint(20, 180),
                stops=            stops,
            ))

    db.commit()

# ── AUTH ─────────────────────────────────────────────────

import hashlib
import hmac
import secrets


def _hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 120_000)
    return f"{salt}${digest.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, _ = stored_hash.split('$', 1)
    except ValueError:
        return False
    return hmac.compare_digest(_hash_password(password, salt), stored_hash)


def create_user(db: Session, data: schemas.UserCreate):
    code = ''.join(random.choices(string.digits, k=6))
    user = models.User(
        name=data.name.strip(),
        email=str(data.email).lower(),
        password_hash=_hash_password(data.password),
        confirmation_code=code,
        is_confirmed=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email.lower()).first()


def confirm_user(db: Session, email: str, code: str):
    user = get_user_by_email(db, email)
    if not user or user.confirmation_code != code:
        return None
    user.is_confirmed = True
    user.confirmation_code = None
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user or not _verify_password(password, user.password_hash):
        return None
    return user


def create_auth_token(db: Session, user: models.User):
    token = secrets.token_urlsafe(32)
    auth_token = models.AuthToken(token=token, user_id=user.id)
    db.add(auth_token)
    db.commit()
    return token


def get_user_by_token(db: Session, token: str):
    auth_token = db.query(models.AuthToken).filter(models.AuthToken.token == token).first()
    return auth_token.user if auth_token else None
