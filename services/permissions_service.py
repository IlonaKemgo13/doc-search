#services/permissions_service.py

from sqlalchemy.orm import Session
from models.utilisateur_doc_permission import UtilisateurDocPermission
from models.permission_model import Permission

def get_user_permissions_for_doc(user_id: int, doc_id: int, db: Session):
    perms = (
        db.query(Permission.nom_permission)
        .join(UtilisateurDocPermission)
        .filter(
            UtilisateurDocPermission.id_utilisateur == user_id,
            UtilisateurDocPermission.id_document == doc_id
        )
        .all()
    )
    return [p.nom_permission for p in perms]