from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite — fișierul skyroute.db va fi creat automat în directorul backend/
DATABASE_URL = "sqlite:///./skyroute.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # necesar pentru SQLite cu FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
