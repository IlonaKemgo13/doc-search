from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models.document_model import Document
from models.procedure_model import Procedure
from models.categorie_model import Categorie
from models.user_model import User
from models.tag_model import Tag
from auth.auth_controller import get_db
from utils.token_helper import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {
        "documents": db.query(Document).count(),
        "categories": db.query(Categorie).filter(Categorie.parent_id == None).count(),
        "procedures": db.query(Procedure).count(),
        "users": db.query(User).count(),
        "tags": db.query(Tag).count()
    }