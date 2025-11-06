from sqlalchemy import Column, Integer, String, Float
from .database import Base

class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Core
    ram_gb = Column(Integer, nullable=False)
    storage_size_gb = Column(Integer, nullable=False)
    storage_type = Column(String(10), nullable=False)  # SSD/HDD

    usb2 = Column(Integer, default=0)
    usb3 = Column(Integer, default=0)
    usbc = Column(Integer, default=0)

    gpu = Column(String(100), nullable=False)
    psu_watts = Column(Integer, nullable=False)
    cpu = Column(String(120), nullable=False)

    # Normalized/derived
    weight_kg = Column(Float, nullable=False)

    # Original inputs (traceability)
    raw_storage = Column(String(50), nullable=False)
    raw_ports = Column(String(200), nullable=False)
    raw_weight = Column(String(50), nullable=False)

    # Convenience/derived
    spec_score = Column(Float, default=0)
