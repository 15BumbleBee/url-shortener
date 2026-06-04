from sqlalchemy import Column, String, Integer, DateTime
from datetime import datetime
from database import Base


class URL(Base):
    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True)
    long_url = Column(String, nullable=False)

    # short_key is the auto-generated 6-char key, e.g. "aB3xYz"
    short_key = Column(String, unique=True, index=True, nullable=False)

    # custom_alias is optional — user can set something like "my-link" instead
    custom_alias = Column(String, unique=True, nullable=True)

    expires_at = Column(DateTime, nullable=True)
    clicks = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
