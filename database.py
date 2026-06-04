from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Using SQLite for local development. Swap this URL for PostgreSQL when deploying.
DATABASE_URL = "sqlite:///./urls.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def get_db():
    # Opens a database session and makes sure it gets closed after the request,
    # even if something goes wrong mid-way.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
