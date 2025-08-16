# routes/procedures_route.py

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from models.procedure_model import Procedure
from schemas.procedure_schema import ProcedureCreate, ProcedureOut, ProcedureWithContent
from database import get_db
from utils.procedure_files import save_procedure_content, load_procedure_content
from utils.token_helper import get_current_user
from models.user_model import User

router = APIRouter(prefix="/procedures", tags=["Procedures"])


class ContentIn(BaseModel):
    content: str


@router.post("", response_model=ProcedureOut)
def create_procedure(
    proc: ProcedureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_proc = Procedure(
        name=proc.name,
        description=proc.description,
        created_by=current_user.id_utilisateur,
    )
    db.add(new_proc)
    db.commit()
    db.refresh(new_proc)
    return new_proc


@router.post("/{procedure_id}/content")
def save_content(
    procedure_id: int,
    payload: ContentIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    proc = db.query(Procedure).filter(Procedure.id_procedure == procedure_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedure not found")

    save_procedure_content(procedure_id, payload.content)
    return {"message": "ok"}


@router.get("/all", response_model=List[ProcedureOut])
def get_all_procedures(db: Session = Depends(get_db)):
    return db.query(Procedure).order_by(Procedure.created_at.desc()).all()


@router.get("/{procedure_id}", response_model=ProcedureWithContent)
def get_procedure(procedure_id: int, db: Session = Depends(get_db)):
    proc = db.query(Procedure).filter(Procedure.id_procedure == procedure_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedure not found")
    html = load_procedure_content(procedure_id)
    base = ProcedureOut.from_orm(proc)
    return ProcedureWithContent(**base.dict(), content=html)


class ProcedureUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


@router.put("/{procedure_id}", response_model=ProcedureOut)
def update_procedure(
    procedure_id: int,
    data: ProcedureUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    proc = db.query(Procedure).filter(Procedure.id_procedure == procedure_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedure not found")

    if data.name is not None:
        proc.name = data.name
    if data.description is not None:
        proc.description = data.description

    db.commit()
    db.refresh(proc)
    return proc


@router.delete("/{procedure_id}")
def delete_procedure(
    procedure_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    proc = db.query(Procedure).filter(Procedure.id_procedure == procedure_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedure not found")


    db.delete(proc)
    db.commit()
    return {"ok": True, "message": "Procedure deleted successfully", "id": procedure_id}