from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..database import get_db
from ..models import Machine
from ..schemas import MachineIn, MachineOut
from ..utils import compute_spec_score

router = APIRouter(prefix="/machines", tags=["machines"])

@router.get("/", response_model=List[MachineOut])
def list_machines(
    q: Optional[str] = Query(None, description="Free-text search across cpu/gpu"),
    min_ram: Optional[int] = Query(None, ge=1),
    min_storage_gb: Optional[int] = Query(None, ge=1),
    storage_type: Optional[str] = Query(None, pattern=r"^(SSD|HDD)$"),
    min_psu_w: Optional[int] = Query(None, ge=1),
    min_usb_total: Optional[int] = Query(None, ge=0),
    max_weight_kg: Optional[float] = Query(None, gt=0),
    order_by: Optional[str] = Query("spec_score", pattern=r"^(spec_score|ram|storage|psu|weight)$"),
    desc: bool = True,
    db: Session = Depends(get_db),
):
    stmt = select(Machine)
    if q:
        stmt = stmt.where((Machine.cpu.ilike(f"%{q}%")) | (Machine.gpu.ilike(f"%{q}%")))
    if min_ram:
        stmt = stmt.where(Machine.ram_gb >= min_ram)
    if min_storage_gb:
        stmt = stmt.where(Machine.storage_size_gb >= min_storage_gb)
    if storage_type:
        stmt = stmt.where(Machine.storage_type == storage_type)
    if min_psu_w:
        stmt = stmt.where(Machine.psu_watts >= min_psu_w)
    if min_usb_total is not None:
        stmt = stmt.where((Machine.usb2 + Machine.usb3 + Machine.usbc) >= min_usb_total)
    if max_weight_kg:
        stmt = stmt.where(Machine.weight_kg <= max_weight_kg)

    if order_by == "ram":
        order_col = Machine.ram_gb
    elif order_by == "storage":
        order_col = Machine.storage_size_gb
    elif order_by == "psu":
        order_col = Machine.psu_watts
    elif order_by == "weight":
        order_col = Machine.weight_kg
    else:
        order_col = Machine.spec_score

    stmt = stmt.order_by(order_col.desc() if desc else order_col.asc())
    rows = db.scalars(stmt).all()
    return rows


@router.get("/{machine_id}", response_model=MachineOut)
def get_machine(machine_id: int, db: Session = Depends(get_db)):
    m = db.get(Machine, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Not found")
    return m


@router.post("/", response_model=MachineOut, status_code=201)
def create_machine(payload: MachineIn, db: Session = Depends(get_db)):
    usb_total = payload.usb2 + payload.usb3 + payload.usbc
    score = compute_spec_score(
        payload.ram_gb, payload.storage_size_gb, payload.storage_type, usb_total, payload.psu_watts, payload.gpu, payload.cpu
    )
    m = Machine(**payload.dict(), spec_score=score)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.put("/{machine_id}", response_model=MachineOut)
def update_machine(machine_id: int, payload: MachineIn, db: Session = Depends(get_db)):
    m = db.get(Machine, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Not found")
    for k, v in payload.dict().items():
        setattr(m, k, v)
    usb_total = m.usb2 + m.usb3 + m.usbc
    m.spec_score = compute_spec_score(
        m.ram_gb, m.storage_size_gb, m.storage_type, usb_total, m.psu_watts, m.gpu, m.cpu
    )
    db.commit()
    db.refresh(m)
    return m


@router.delete("/{machine_id}", status_code=204)
def delete_machine(machine_id: int, db: Session = Depends(get_db)):
    m = db.get(Machine, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(m)
    db.commit()
    return
