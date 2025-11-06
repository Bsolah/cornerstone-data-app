from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from ..database import get_db
from ..models import Machine
from ..schemas import MachineOut

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/summary")
def stats_summary(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Machine.id)))
    avg_ram = db.scalar(select(func.avg(Machine.ram_gb)))
    avg_storage = db.scalar(select(func.avg(Machine.storage_size_gb)))
    avg_weight = db.scalar(select(func.avg(Machine.weight_kg)))
    avg_psu = db.scalar(select(func.avg(Machine.psu_watts)))
    max_score = db.scalar(select(func.max(Machine.spec_score)))

    return {
        "total": total,
        "avg_ram_gb": round(avg_ram or 0, 2),
        "avg_storage_gb": round(avg_storage or 0, 2),
        "avg_weight_kg": round(avg_weight or 0, 2),
        "avg_psu_watts": round(avg_psu or 0, 2),
        "max_spec_score": round(max_score or 0, 2),
    }


@router.get("/top", response_model=List[MachineOut])
def top_machines(limit: int = 5, db: Session = Depends(get_db)):
    stmt = select(Machine).order_by(Machine.spec_score.desc()).limit(limit)
    return db.scalars(stmt).all()


@router.get("/recommend/psu")
def recommend_psu(gpu: str = Query(..., description="GPU name, e.g., 'GTX 1080'")):
    guide = {
        "1080": 600,
        "960": 500,
        "770": 500,
        "RX 480": 550,
        "R9 380": 500,
        "R7 360": 450,
        "W4100": 400,
    }
    for k, v in guide.items():
        if k.lower() in gpu.lower():
            return {"gpu": gpu, "recommended_psu_watts": v}
    return {"gpu": gpu, "recommended_psu_watts": 500}
