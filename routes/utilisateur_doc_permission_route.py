from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.utilisateur_doc_permission import UtilisateurDocPermission
from models.permission_model import Permission
from schemas.permission_schema import UtilisateurDocPErmissionOut

router = APIRouter()

@router.post("/assign-permission/")
def assign_permission(payload: UtilisateurDocPErmissionOut, db: Session = Depends(get_db)):
    # Check if permission exists
    permission = db.query(Permission).filter_by(id_permission=payload.id_permission).first()
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")

    # Check if user already has this permission for the document
    existing = db.query(UtilisateurDocPermission).filter_by(
        id_utilisateur=payload.id_utilisateur,
        id_document=payload.id_document,
        id_permission=payload.id_permission
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Permission already assigned")

    # Assign permission
    new_perm = UtilisateurDocPermission(
        id_utilisateur=payload.id_utilisateur,
        id_document=payload.id_document,
        id_permission=payload.id_permission
    )
    db.add(new_perm)
    db.commit()
    db.refresh(new_perm)
    return {"message": "Permission assigned successfully"}