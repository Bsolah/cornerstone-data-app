from fastapi import FastAPI

from .database import Base, engine
from .models import Machine
from .seed import bootstrap_seed

# Routers
from .routers import machines, stats
from .ui import router as ui_router

app = FastAPI(title="Cornerstone Data Exercise API", version="1.0")

# Create tables
Base.metadata.create_all(engine)

# Seed on startup
@app.on_event("startup")
def on_startup():
    from .database import SessionLocal
    with SessionLocal() as db:
        bootstrap_seed(db)

# Include routers
app.include_router(machines.router)
app.include_router(stats.router)
app.include_router(ui_router)
        