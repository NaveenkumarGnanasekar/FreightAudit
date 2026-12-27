from typing import Literal
from pydantic import BaseModel, Field

class BillIn(BaseModel):
    vendor: str
    lr_no: str
    rate_per_t: float = Field(ge=0)
    weight_t: float = Field(gt=0)
    total: float = Field(ge=0)
    detention: float = Field(0, ge=0)
    extras: float = Field(0, ge=0)

class ContractIn(BaseModel):
    rate_per_t: float = Field(gt=0)
    min_weight_t: float = 0
    free_hours: float = 0
    detention_per_hour: float = 0
    allowed_extras: float = 0

class ProofIn(BaseModel):
    weight_t: float = Field(gt=0)
    wait_hours: float = 0
    shortage_t: float = 0

class AuditRequest(BaseModel):
    bill: BillIn
    contract: ContractIn
    proof: ProofIn

class NewUser(BaseModel):
    email: str
    password: str = Field(min_length=8)
    role: Literal["admin", "accounts_exec", "accounts_mgr", "auditor"]
