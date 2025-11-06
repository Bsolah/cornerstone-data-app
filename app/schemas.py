from pydantic import BaseModel, Field, validator

class MachineIn(BaseModel):
    ram_gb: int = Field(..., ge=1)
    storage_size_gb: int = Field(..., ge=1)
    storage_type: str = Field(..., pattern=r"^(SSD|HDD)$")
    usb2: int = Field(0, ge=0)
    usb3: int = Field(0, ge=0)
    usbc: int = Field(0, ge=0)
    gpu: str
    psu_watts: int = Field(..., ge=1)
    cpu: str
    weight_kg: float = Field(..., gt=0)
    raw_storage: str
    raw_ports: str
    raw_weight: str

    @validator("storage_type")
    def upcase(cls, v):
        return v.upper()

class MachineOut(MachineIn):
    id: int
    spec_score: float

    class Config:
        orm_mode = True
