import re
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from .models import Machine
from .utils import (
    parse_storage_to_gb, parse_ports, parse_weight_to_kg, parse_psu_watts, compute_spec_score
)

RAW_ROWS = [
    {"ram": "8 GB", "storage": "1 TB SSD", "ports": "2 x USB 3.0, 4 x USB 2.0",
     "gpu": "NVIDIA GeForce GTX 770", "weight": "8.1 kg", "psu": "500 W PSU",
     "cpu": "Intel® Celeron™ N3050 Processor"},
    {"ram": "16 GB", "storage": "2 TB HDD", "ports": "3 x USB 3.0, 4 x USB 2.0",
     "gpu": "NVIDIA GeForce GTX 960", "weight": "12 kg", "psu": "500 W PSU",
     "cpu": "AMD FX 4300 Processor"},
    {"ram": "8 GB", "storage": "3 TB HDD", "ports": "4 x USB 3.0, 4 x USB 2.0",
     "gpu": "Radeon R7360", "weight": "16 lb", "psu": "450 W PSU",
     "cpu": "AMD Athlon Quad-Core APU Athlon 5150"},
    {"ram": "16 GB", "storage": "4 TB HDD", "ports": "5 x USB 2.0, 4 x USB 3.0",
     "gpu": "NVIDIA GeForce GTX 1080", "weight": "13.8 lb", "psu": "500 W PSU",
     "cpu": "AMD FX 8-Core Black Edition FX-8350"},
    {"ram": "32 GB", "storage": "750 GB SDD", "ports": "2 x USB 3.0, 2 x USB 2.0, 1 x USB C",
     "gpu": "Radeon RX 480", "weight": "7 kg", "psu": "1000 W PSU",
     "cpu": "AMD FX 8-Core Black Edition FX-8370"},
    {"ram": "32 GB", "storage": "2 TB SDD", "ports": "2 x USB C, 4 x USB 3.0",
     "gpu": "Radeon R9 380", "weight": "6 kg", "psu": "450 W PSU",
     "cpu": "Intel Core i7-6700K 4GHz Processor"},
    {"ram": "8 GB", "storage": "2 TB HDD", "ports": "8 x USB 3.0",
     "gpu": "NVIDIA GeForce GTX 1080", "weight": "15 lb", "psu": "1000 W PSU",
     "cpu": "Intel® Core™ i5-6400 Processor"},
    {"ram": "16 GB", "storage": "500 GB SDD", "ports": "4 x USB 2.0",
     "gpu": "NVIDIA GeForce GTX 770", "weight": "8 lb", "psu": "750 W PSU",
     "cpu": "Intel® Core™ i5-6400 Processor"},
    {"ram": "2 GB", "storage": "2 TB HDD", "ports": "10 x USB 3.0, 10 x USB 2.0, 10 x USB C",
     "gpu": "AMD FirePro W4100", "weight": "9 kg", "psu": "508 W PSU",
     "cpu": "Intel Core i7 Extreme Edition 3 GHz Processor"},
    {"ram": "512 MB", "storage": "80 GB SSD", "ports": "19 x USB 3.0, 4 x USB 2.0",
     "gpu": "Radeon RX 480", "weight": "22 lb", "psu": "700 W PSU",
     "cpu": "Intel® Core™ i5-6400 Processor"},
]

def bootstrap_seed(db: Session) -> None:
    # if there are rows, do nothing
    count = db.scalar(select(func.count(Machine.id)))
    if count and count > 0:
        return

    for row in RAW_ROWS:
        ram = int(re.findall(r"\d+", row["ram"])[0])
        storage_gb, stype = parse_storage_to_gb(row["storage"])  # normalizes SDD->SSD
        u2, u3, uc = parse_ports(row["ports"])
        weight_kg = parse_weight_to_kg(row["weight"])
        psu_w = parse_psu_watts(row["psu"])
        usb_total = u2 + u3 + uc
        score = compute_spec_score(ram, storage_gb, stype, usb_total, psu_w, row["gpu"], row["cpu"])

        m = Machine(
            ram_gb=ram,
            storage_size_gb=storage_gb,
            storage_type=stype,
            usb2=u2,
            usb3=u3,
            usbc=uc,
            gpu=row["gpu"],
            psu_watts=psu_w,
            cpu=row["cpu"],
            weight_kg=weight_kg,
            raw_storage=row["storage"],
            raw_ports=row["ports"],
            raw_weight=row["weight"],
            spec_score=score,
        )
        db.add(m)
    db.commit()
