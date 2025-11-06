# Cornerstone Data Exercise – FastAPI + SQLite

This project ingests messy PC-spec rows, normalizes them, and exposes CRUD + analytics APIs with a minimal HTML UI.

## Run
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
