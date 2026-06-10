from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    email           = Column(String(120), unique=True, nullable=False, index=True)
    hashed_password = Column(String(200), nullable=False)
    full_name       = Column(String(100), nullable=False)
    is_verified     = Column(Boolean, default=False)
    is_active       = Column(Boolean, default=True)
    role            = Column(String(20), default="user")  # "user" | "admin"
    verify_token    = Column(String(64), nullable=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())

    bookings = relationship("Booking", back_populates="user")


class Airport(Base):
    __tablename__ = "airports"

    id      = Column(Integer, primary_key=True, index=True)
    code    = Column(String(3), unique=True, nullable=False, index=True)
    name    = Column(String(100), nullable=False)
    city    = Column(String(80), nullable=False)
    country = Column(String(80), nullable=False)

    departures = relationship("Flight", back_populates="origin_airport",     foreign_keys="Flight.origin_id")
    arrivals   = relationship("Flight", back_populates="destination_airport", foreign_keys="Flight.destination_id")


class Flight(Base):
    __tablename__ = "flights"

    id               = Column(Integer, primary_key=True, index=True)
    flight_number    = Column(String(10), nullable=False)
    airline          = Column(String(80), nullable=False)
    origin_id        = Column(Integer, ForeignKey("airports.id"), nullable=False)
    destination_id   = Column(Integer, ForeignKey("airports.id"), nullable=False)
    departure_time   = Column(String(5), nullable=False)
    arrival_time     = Column(String(5), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    departure_date   = Column(Date, nullable=False)
    price_economy    = Column(Float, nullable=False)
    price_business   = Column(Float, nullable=False)
    price_first      = Column(Float, nullable=False)
    seats_available  = Column(Integer, default=150)
    stops            = Column(Integer, default=0)

    origin_airport      = relationship("Airport", back_populates="departures",  foreign_keys=[origin_id])
    destination_airport = relationship("Airport", back_populates="arrivals",    foreign_keys=[destination_id])
    bookings            = relationship("Booking", back_populates="flight")


class Booking(Base):
    __tablename__ = "bookings"

    id              = Column(Integer, primary_key=True, index=True)
    reference       = Column(String(8), unique=True, nullable=False, index=True)
    flight_id       = Column(Integer, ForeignKey("flights.id"), nullable=False)
    user_id         = Column(Integer, ForeignKey("users.id"), nullable=True)
    passenger_name  = Column(String(100), nullable=False)
    passenger_email = Column(String(100), nullable=False)
    passengers      = Column(Integer, default=1)
    cabin_class     = Column(String(20), default="economy")
    total_price     = Column(Float, nullable=False)
    is_cancelled    = Column(Boolean, default=False)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())

    flight = relationship("Flight", back_populates="bookings")
    user   = relationship("User",   back_populates="bookings")
