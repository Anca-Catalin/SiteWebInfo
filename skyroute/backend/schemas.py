from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date, datetime


# ── AIRPORT ──────────────────────────────────────────────

class AirportOut(BaseModel):
    id:      int
    code:    str
    name:    str
    city:    str
    country: str

    class Config:
        from_attributes = True


# ── FLIGHT ───────────────────────────────────────────────

class FlightOut(BaseModel):
    id:               int
    flight_number:    str
    airline:          str
    departure_time:   str
    arrival_time:     str
    duration_minutes: int
    departure_date:   date
    price_economy:    float
    price_business:   float
    price_first:      float
    seats_available:  int
    stops:            int
    origin_airport:      AirportOut
    destination_airport: AirportOut

    class Config:
        from_attributes = True


# ── BOOKING ──────────────────────────────────────────────

class BookingCreate(BaseModel):
    flight_id:       int         = Field(..., description="ID-ul zborului ales")
    passenger_name:  str         = Field(..., min_length=2, max_length=100)
    passenger_email: str         = Field(..., description="Email pasager")
    passengers:      int         = Field(1, ge=1, le=9)
    cabin_class:     str         = Field("economy", pattern="^(economy|business|first)$")

class BookingOut(BaseModel):
    id:              int
    reference:       str
    flight_id:       int
    passenger_name:  str
    passenger_email: str
    passengers:      int
    cabin_class:     str
    total_price:     float
    is_cancelled:    bool
    created_at:      datetime
    flight:          FlightOut

    class Config:
        from_attributes = True
