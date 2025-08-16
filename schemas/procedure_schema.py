from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProcedureBase(BaseModel):
    name: str
    description: Optional[str] = None

class ProcedureCreate(ProcedureBase):
    pass

class ProcedureOut(ProcedureBase):
    id_procedure: int
    created_by: int
    created_at: datetime

    class Config:
        orm_mode = True

class ProcedureWithContent(ProcedureOut):
    content: str = ""