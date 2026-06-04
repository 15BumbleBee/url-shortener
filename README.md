# URL Shortener

A simple URL shortening service built with FastAPI and SQLite. Paste a long URL, get a short one back. Supports custom aliases, expiration dates, click tracking, QR code generation, and a history table that persists across sessions.

## Features

- Shorten any URL to a 6-character key
- Set a custom alias instead of a random key
- Set an expiration date — the link stops working after that
- Click counter updates every time someone follows a short link
- QR code generation for any shortened URL
- History table in the browser showing all your links with stats

## Project Structure

```
url-shortener/
├── main.py          # All API routes (shorten, redirect, stats, QR)
├── database.py      # Database connection and session setup
├── models.py        # URL table definition
├── requirements.txt # Python dependencies
└── templates/
    └── index.html   # Frontend — single HTML file, no frameworks
```

## Getting Started

**1. Clone the repo**

```bash
git clone https://github.com/your-username/url-shortener.git
cd url-shortener
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the server**

```bash
uvicorn main:app --reload
```

Open `http://localhost:8000` in your browser.

## API Endpoints

| Method | Endpoint         | Description                        |
|--------|------------------|------------------------------------|
| GET    | `/`              | Frontend UI                        |
| POST   | `/shorten`       | Create a short URL                 |
| GET    | `/{key}`         | Redirect to the original URL       |
| GET    | `/stats/{key}`   | Get click count and metadata       |
| GET    | `/qr/{key}`      | Get QR code as PNG image           |

**POST /shorten — request body**

```json
{
  "long_url": "https://example.com/very/long/path",
  "custom_alias": "my-link",
  "expires_days": 7
}
```

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- SQLite — database (zero setup for local dev)
- [qrcode](https://github.com/lincolnloop/python-qrcode) — QR code generation
- Vanilla HTML/CSS/JS — no frontend framework

## Notes

- The history table in the browser is stored in `localStorage`, so it is device-specific. The actual click counts and metadata live in the SQLite database.
- To deploy this on a server, replace the SQLite `DATABASE_URL` in `database.py` with a PostgreSQL connection string and update the `http://localhost:8000` base URL in `main.py`.
