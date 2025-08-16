from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.permissions_service import get_user_permissions_for_doc
from schemas.permission_schema import UtilisateurDocPErmissionOut
from typing import List

router = APIRouter()

@router.get("/permissions/{user_id}/{doc_id}", response_model=List[UtilisateurDocPErmissionOut])
def check_permissions(user_id: int, doc_id: int, db: Session = Depends(get_db)):
    permissions = get_user_permissions_for_doc(user_id, doc_id, db)
    if not permissions:
        raise HTTPException(status_code=404, detail="No permissions found")
    return permissions

@router.post("/assign")
def assign_permissions(data: UtilisateurDocPErmissionOut, db: Session = Depends(get_db)):
    get_user_permissions_for_doc(
        doc_id=data.id_document,
        user_id=data.id_utilisateur,
        permission_ids=data.id_permissions,
        db=db
    )
    return {"message": "Permissions assigned successfully"}