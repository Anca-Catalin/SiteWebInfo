from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date, datetime


# ── AIRPORT ──────────────────────────────────────────────

class AirportOut(BaseModel):
    id: int; code: str; name: str; city: str; country: str
    class Config: from_attributes = True

class AirportCreate(BaseModel):
    code:    str = Field(..., min_length=2, max_length=4)
    name:    str = Field(..., min_length=3)
    city:    str = Field(..., min_length=2)
    country: str = Field(..., min_length=2)

class AirportUpdate(BaseModel):
    name:    Optional[str] = None
    city:    Optional[str] = None
    country: Optional[str] = None


# ── FLIGHT ───────────────────────────────────────────────

class FlightOut(BaseModel):
    id: int; flight_number: str; airline: str
    departure_time: str; arrival_time: str; duration_minutes: int
    departure_date: date
    price_economy: float; price_business: float; price_first: float
    seats_available: int; stops: int
    origin_airport: AirportOut; destination_airport: AirportOut
    class Config: from_attributes = True

class FlightCreate(BaseModel):
    flight_number:    str
    airline:          str
    origin_id:        int
    destination_id:   int
    departure_time:   str = Field(..., pattern=r"^\d{2}:\d{2}$")
    arrival_time:     str = Field(..., pattern=r"^\d{2}:\d{2}$")
    duration_minutes: int = Field(..., ge=1)
    departure_date:   date
    price_economy:    float = Field(..., gt=0)
    price_business:   float = Field(..., gt=0)
    price_first:      float = Field(..., gt=0)
    seats_available:  int   = Field(150, ge=0)
    stops:            int   = Field(0, ge=0)

class FlightUpdate(BaseModel):
    price_economy:   Optional[float] = None
    price_business:  Optional[float] = None
    price_first:     Optional[float] = None
    seats_available: Optional[int]   = None
    departure_time:  Optional[str]   = None
    arrival_time:    Optional[str]   = None


# ── USER ─────────────────────────────────────────────────

class UserRegister(BaseModel):
    email:     EmailStr
    password:  str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2)

class UserLogin(BaseModel):
    email: EmailStr; password: str

class UserOut(BaseModel):
    id: int; email: str; full_name: str
    is_verified: bool; is_active: bool; role: str; created_at: datetime
    class Config: from_attributes = True

class TokenOut(BaseModel):
    access_token: str; token_type: str = "bearer"; user: UserOut

class UserUpdateRole(BaseModel):
    role: str = Field(..., pattern="^(user|admin)$")

class UserUpdateActive(BaseModel):
    is_active: bool


# ── BOOKING ──────────────────────────────────────────────

class BookingCreate(BaseModel):
    flight_id:       int
    passenger_name:  str = Field(..., min_length=2)
    passenger_email: str
    passengers:      int = Field(1, ge=1, le=9)
    cabin_class:     str = Field("economy", pattern="^(economy|business|first)$")

class BookingOut(BaseModel):
    id: int; reference: str; flight_id: int
    passenger_name: str; passenger_email: str
    passengers: int; cabin_class: str; total_price: float
    is_cancelled: bool; created_at: datetime; flight: FlightOut
    class Config: from_attributes = True


# ── STATS ────────────────────────────────────────────────

class StatsOut(BaseModel):
    total_bookings:    int
    active_bookings:   int
    cancelled_bookings:int
    total_revenue:     float
    total_users:       int
    verified_users:    int
    total_flights:     int
    total_airports:    int
