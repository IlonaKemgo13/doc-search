# routes/poste_route.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.poste_model import Poste
from schemas.poste_schema import PosteCreate

router = APIRouter(prefix="/postes", tags=["Postes"])


@router.get("/")
def get_all_postes(db: Session = Depends(get_db)):
    return db.query(Poste).all()

@router.post("/add", status_code=status.HTTP_201_CREATED)
def create_poste(poste: PosteCreate, db: Session = Depends(get_db)):
    existing = db.query(Poste).filter_by(nom_poste=poste.nom_poste).first()
    if existing:
        raise HTTPException(status_code=400, detail="Poste already exists")

    new_poste = Poste(
        nom_poste=poste.nom_poste,
        description=poste.description
    )
    db.add(new_poste)
    db.commit()
    db.refresh(new_poste)
    return new_poste