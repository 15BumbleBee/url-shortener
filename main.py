from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import Optional
import random
import string
import qrcode
import io

from database import engine, get_db, Base
from models import URL

# Create the database tables on startup if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI()


def generate_key(length=6):
    # Generates a random alphanumeric key like "aB3xYz"
    # We use both upper and lowercase letters plus digits for a good spread of combinations
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


class URLRequest(BaseModel):
    long_url: str
    custom_alias: Optional[str] = None
    expires_days: Optional[int] = None


@app.get("/", response_class=HTMLResponse)
def home():
    with open("templates/index.html") as f:
        return f.read()


@app.post("/shorten")
def shorten_url(request: URLRequest, db: Session = Depends(get_db)):
    if request.custom_alias:
        # Make sure the alias isn't already taken before using it
        existing = db.query(URL).filter(URL.custom_alias == request.custom_alias).first()
        if existing:
            raise HTTPException(status_code=400, detail="Alias already taken.")
        key = request.custom_alias
    else:
        # Keep generating until we land on a key that isn't already in the database.
        # Collisions are rare with 6 chars but worth handling properly.
        key = generate_key()
        while db.query(URL).filter(URL.short_key == key).first():
            key = generate_key()

    expires_at = None
    if request.expires_days:
        expires_at = datetime.utcnow() + timedelta(days=request.expires_days)

    url = URL(
        long_url=request.long_url,
        short_key=key,
        custom_alias=request.custom_alias,
        expires_at=expires_at,
    )
    db.add(url)
    db.commit()

    return {"short_url": f"http://localhost:8000/{key}", "key": key}


@app.get("/qr/{key}")
def generate_qr(key: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(
        (URL.short_key == key) | (URL.custom_alias == key)
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found.")

    # Generate the QR code in memory and return it directly as a PNG image
    qr = qrcode.make(f"http://localhost:8000/{key}")
    buf = io.BytesIO()
    qr.save(buf, format="PNG")
    buf.seek(0)

    return StreamingResponse(buf, media_type="image/png")


@app.get("/stats/{key}")
def get_stats(key: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(
        (URL.short_key == key) | (URL.custom_alias == key)
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found.")

    return {
        "short_key": url.short_key,
        "long_url": url.long_url,
        "clicks": url.clicks,
        "created_at": url.created_at,
        "expires_at": url.expires_at,
    }


@app.get("/{key}")
def redirect_url(key: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(
        (URL.short_key == key) | (URL.custom_alias == key)
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found.")

    if url.expires_at and datetime.utcnow() > url.expires_at:
        raise HTTPException(status_code=410, detail="This link has expired.")

    # Increment the click counter every time someone follows the short link
    url.clicks += 1
    db.commit()

    return RedirectResponse(url.long_url)
