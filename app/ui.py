from typing import Optional
from fastapi import APIRouter, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy.orm import Session

from .database import get_db
from .utils import parse_storage_to_gb, parse_ports, parse_weight_to_kg, parse_psu_watts, compute_spec_score
from .models import Machine
from .routers.machines import list_machines as list_api_machines
router = APIRouter(tags=["ui"])
templates = Jinja2Templates(directory="templates")

def _to_int(val: Optional[str]) -> Optional[int]:
    if not val:
        return None
    return int(val)

def _to_float(val: Optional[str]) -> Optional[float]:
    if not val:
        return None
    return float(val)

@router.get("/ui", response_class=HTMLResponse)
def ui_list(
    request: Request,
    db: Session = Depends(get_db),
):
    qp = request.query_params  # raw strings, no validation = no 422
    q = qp.get("q")
    min_ram_i = _to_int(qp.get("min_ram"))
    min_storage_i = _to_int(qp.get("min_storage_gb"))
    storage_type_v = qp.get("storage_type") or None
    min_psu_i = _to_int(qp.get("min_psu_w"))
    max_weight_f = _to_float(qp.get("max_weight_kg"))

    items = list_api_machines(
        q=q,
        min_ram=min_ram_i,
        min_storage_gb=min_storage_i,
        storage_type=storage_type_v,
        min_psu_w=min_psu_i,
        min_usb_total=None,
        max_weight_kg=max_weight_f,
        order_by="spec_score",
        desc=True,
        db=db,
    )

    return templates.TemplateResponse("ui.html", {
        "request": request,
        "machines": items,
        # echo the raw inputs back to form fields
        "q": q or "",
        "min_ram": qp.get("min_ram") or "",
        "min_storage_gb": qp.get("min_storage_gb") or "",
        "storage_type": qp.get("storage_type") or "",
        "min_psu_w": qp.get("min_psu_w") or "",
        "max_weight_kg": qp.get("max_weight_kg") or "",
    })


@router.post("/ui/create")
def ui_create(
    ram_gb: int = Form(...),
    raw_storage: str = Form(...),
    raw_ports: str = Form(...),
    gpu: str = Form(...),
    raw_weight: str = Form(...),
    raw_psu: str = Form(...),
    cpu: str = Form(...),
    db: Session = Depends(get_db),
):
    storage_gb, stype = parse_storage_to_gb(raw_storage)
    u2, u3, uc = parse_ports(raw_ports)
    weight_kg = parse_weight_to_kg(raw_weight)
    psu_w = parse_psu_watts(raw_psu)

    usb_total = u2 + u3 + uc
    score = compute_spec_score(ram_gb, storage_gb, stype, usb_total, psu_w, gpu, cpu)

    m = Machine(
        ram_gb=ram_gb,
        storage_size_gb=storage_gb,
        storage_type=stype,
        usb2=u2,
        usb3=u3,
        usbc=uc,
        gpu=gpu,
        psu_watts=psu_w,
        cpu=cpu,
        weight_kg=weight_kg,
        raw_storage=raw_storage,
        raw_ports=raw_ports,
        raw_weight=raw_weight,
        spec_score=score,
    )
    db.add(m)
    db.commit()
    return RedirectResponse(url="/ui", status_code=303)


@router.post("/ui/delete/{machine_id}")
def ui_delete(machine_id: int, db: Session = Depends(get_db)):
    m = db.get(Machine, machine_id)
    if m:
        db.delete(m)
        db.commit()
    return RedirectResponse(url="/ui", status_code=303)
