# routes/document_route.py

import traceback
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Body, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload
from models.document_model import Document
from models.categorie_model import Categorie
from models.tag_model import Tag
from models.historique_model import HistoriqueModification
from services.notification_service import create_notification
from models.document_tag_model import DocumentTag
from models.notification_model import Notification
from schemas.document_schema import DocumentOut
from database import get_db
from utils.token_helper import get_current_user
from models.user_model import User
import shutil
import os, pathlib
from datetime import datetime
from typing import List

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(
    titre: str = Form(...),
    description: str = Form(...),
    id_categorie: int = Form(...),
    tags: str = Form(""),
    chemin_fichier: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Save the file
        upload_dir = "uploaded_docs"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, chemin_fichier.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(chemin_fichier.file, buffer)

        # Create document entry
        doc = Document(
            titre=titre,
            description=description,
            chemin_fichier=file_path,
            type_fichier=chemin_fichier.content_type,
            id_categorie=id_categorie,
            date_upload=datetime.utcnow(),
            id_utilisateur=current_user.id_utilisateur,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # Historique: add
        hist = HistoriqueModification(
            id_document=doc.id_document,
            id_utilisateur=current_user.id_utilisateur,
            action="add",
        )
        db.add(hist)
        db.commit()

        # Handle tags
        if tags.strip():
            tag_names = [tag.strip() for tag in tags.split(",") if tag.strip()]
            for name in tag_names:
                existing_tag = db.query(Tag).filter(Tag.nom_tag == name).first()
                if not existing_tag:
                    existing_tag = Tag(nom_tag=name)
                    db.add(existing_tag)
                    db.commit()
                    db.refresh(existing_tag)

                doc_tag = DocumentTag(id_document=doc.id_document, id_tag=existing_tag.id_tag)
                db.add(doc_tag)

        db.commit()

        # Notify others (FK-safe)
        all_users = db.query(User).filter(User.id_utilisateur != current_user.id_utilisateur).all()
        for user in all_users:
            create_notification(
                db=db,
                id_utilisateur=user.id_utilisateur,
                id_document=doc.id_document,
                message=f"Document '{doc.titre}' uploaded successfully.",
            )

        return {"message": "Document uploaded successfully", "document": doc}

    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/recent")
def get_recent_documents(db: Session = Depends(get_db)):
    documents = (
        db.query(Document)
        .join(Categorie, Document.id_categorie == Categorie.id_categorie)
        .join(User, Document.id_utilisateur == User.id_utilisateur)
        .order_by(Document.date_upload.desc())
        .limit(5)
        .all()
    )

    def safe_size(path: str) -> float:
        try:
            return round(os.path.getsize(path) / 1024, 2)
        except Exception:
            return 0.0

    return [
        {
            "id": doc.id_document,
            "titre": doc.titre,
            "description": doc.description,
            "tags": [tag.nom_tag for tag in doc.tags],
            "category": doc.categorie.nom_categorie,
            "size_kb": safe_size(doc.chemin_fichier),
            "uploaded_by": doc.utilisateur.nom,
            "date": doc.date_upload,
            "chemin_fichier": doc.chemin_fichier,
        }
        for doc in documents
    ]


@router.get("/all")
def get_all_documents(db: Session = Depends(get_db)):
    documents = (
        db.query(Document)
        .join(Categorie, Document.id_categorie == Categorie.id_categorie)
        .join(User, Document.id_utilisateur == User.id_utilisateur)
        .order_by(Document.date_upload.desc())
        .all()
    )

    def safe_size(path: str) -> float:
        try:
            return round(os.path.getsize(path) / 1024, 2)
        except Exception:
            return 0.0

    result = []
    for doc in documents:
        tag_records = (
            db.query(Tag)
            .join(DocumentTag, Tag.id_tag == DocumentTag.id_tag)
            .filter(DocumentTag.id_document == doc.id_document)
            .all()
        )
        tag_names = [tag.nom_tag for tag in tag_records]

        result.append(
            {
                "id": doc.id_document,
                "titre": doc.titre,
                "description": doc.description,
                "tags": tag_names,
                "category": doc.categorie.nom_categorie,
                "size_kb": safe_size(doc.chemin_fichier),
                "uploaded_by": doc.utilisateur.nom,
                "date": doc.date_upload,
                "chemin_fichier": doc.chemin_fichier,
            }
        )

    return result


@router.get("/search_by_tag")
def search_by_tag(tag: str, db: Session = Depends(get_db)):
    matching_tags = db.query(Tag).filter(Tag.nom_tag.ilike(f"%{tag}%")).all()
    if not matching_tags:
        return []

    tag_ids = [t.id_tag for t in matching_tags]
    doc_tags = db.query(DocumentTag).filter(DocumentTag.id_tag.in_(tag_ids)).all()
    doc_ids = {dt.id_document for dt in doc_tags}

    def safe_size(path: str) -> float:
        try:
            return round(os.path.getsize(path) / 1024, 2)
        except Exception:
            return 0.0

    documents = (
        db.query(Document)
        .filter(Document.id_document.in_(doc_ids))
        .join(User, Document.id_utilisateur == User.id_utilisateur)
        .all()
    )

    return [
        {
            "id": doc.id_document,
            "titre": doc.titre,
            "category": doc.categorie.nom_categorie,
            "description": doc.description,
            "size_kb": safe_size(doc.chemin_fichier),
            "uploaded_by": doc.utilisateur.nom,
            "date": doc.date_upload,
            "chemin_fichier": doc.chemin_fichier,
        }
        for doc in documents
    ]


@router.get("/search_by_tag_in_category")
def search_by_tag_in_category(
    tag: str,
    # accept either ?category=... OR ?id_categorie=...
    category: int | None = Query(None),
    id_categorie: int | None = Query(None),
    db: Session = Depends(get_db),
):
    cat_id = category if category is not None else id_categorie
    if cat_id is None:
        raise HTTPException(status_code=422, detail="category (or id_categorie) is required")

    def safe_size(path: str) -> float:
        try:
            return round(os.path.getsize(path) / 1024, 2)
        except Exception:
            return 0.0

    documents = (
        db.query(Document)
        .join(DocumentTag, DocumentTag.id_document == Document.id_document)
        .join(Tag, Tag.id_tag == DocumentTag.id_tag)
        .filter(
            Tag.nom_tag.ilike(f"%{tag}%"),
            Document.id_categorie == cat_id,
        )
        .all()
    )

    result = []
    for doc in documents:
        result.append(
            {
                "id": doc.id_document,
                "titre": doc.titre,
                "uploaded_by": doc.utilisateur.nom,
                "date": doc.date_upload,
                "chemin_fichier": doc.chemin_fichier,
                "size_kb": safe_size(doc.chemin_fichier),
            }
        )

    return result


@router.get("/preview/{document_id}")
def preview_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id_document == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")

    src = doc.chemin_fichier
    if not src or not os.path.exists(src):
        raise HTTPException(404, "File not found on server")

    ext = pathlib.Path(src).suffix.lower()

    # If already PDF, stream inline
    if ext == ".pdf":
        return FileResponse(
            src,
            media_type="application/pdf",
            headers={"Content-Disposition": f'inline; filename="{os.path.basename(src)}"'},
        )

    # Everything else: download
    return FileResponse(
        src,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{os.path.basename(src)}"'},
    )


@router.get("/download/{document_id}")
def download_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id_document == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = document.chemin_fichier
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on server")

    file_ext = os.path.splitext(file_path)[1]
    doc_name = f"{document.titre}{file_ext}"

    return FileResponse(
        path=file_path,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{doc_name}"'},
    )


@router.put("/update/{document_id}")
def update_document(
    document_id: int,
    data: dict = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(Document).filter(Document.id_document == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if doc.id_utilisateur != current_user.id_utilisateur and current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="Permission denied")

    doc.titre = data.get("titre", doc.titre)
    doc.description = data.get("description", doc.description)

    # Update tags
    db.query(DocumentTag).filter(DocumentTag.id_document == document_id).delete()
    db.commit()

    tag_names = [tag.strip() for tag in data.get("tags", []) if tag.strip()]
    for name in tag_names:
        tag = db.query(Tag).filter(Tag.nom_tag == name).first()
        if not tag:
            tag = Tag(nom_tag=name)
            db.add(tag)
            db.commit()
            db.refresh(tag)

        doc_tag = DocumentTag(id_document=doc.id_document, id_tag=tag.id_tag)
        db.add(doc_tag)

    db.commit()
    db.refresh(doc)

    # Historique: edit
    hist = HistoriqueModification(
        id_document=doc.id_document,
        id_utilisateur=current_user.id_utilisateur,
        action="edit",
    )
    db.add(hist)
    db.commit()

    # Notifications
    all_users = db.query(User).filter(User.id_utilisateur != current_user.id_utilisateur).all()
    for user in all_users:
        create_notification(
            db=db,
            id_utilisateur=user.id_utilisateur,
            id_document=doc.id_document,
            message=f"Document '{doc.titre}' was modified by '{current_user.nom}'.",
        )

    return {"message": "Document updated successfully"}


@router.delete("/delete/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Charger le document
    doc = db.query(Document).filter(Document.id_document == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc_id = doc.id_document
    doc_title = doc.titre or str(doc_id)
    file_path = doc.chemin_fichier

    try:
        # Récupérer les tags liés AVANT suppression des liaisons
        tag_ids = [
            t.id_tag
            for t in db.query(DocumentTag.id_tag)
                      .filter(DocumentTag.id_document == doc_id)
                      .all()
        ]

        # Supprimer dépendances liées à ce document
        db.query(DocumentTag).filter(
            DocumentTag.id_document == doc_id
        ).delete(synchronize_session=False)

        db.query(Notification).filter(
            Notification.id_document == doc_id
        ).delete(synchronize_session=False)

        db.query(HistoriqueModification).filter(
            HistoriqueModification.id_document == doc_id
        ).delete(synchronize_session=False)

        # Élaguer les tags orphelins
        for tag_id in tag_ids:
            still_used = db.query(DocumentTag).filter(
                DocumentTag.id_tag == tag_id
            ).count() > 0
            if not still_used:
                db.query(Tag).filter(Tag.id_tag == tag_id).delete(synchronize_session=False)

        # Supprimer fichier physique
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass  # ignorer erreur disque

        # Supprimer le document
        db.delete(doc)
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Deletion failed: {e}")

    # (Optionnel) Notifications sans FK vers le document supprimé
    try:
        all_users = db.query(User).filter(User.id_utilisateur != current_user.id_utilisateur).all()
        for user in all_users:
            # IMPORTANT: pas de FK vers un doc supprimé
            create_notification(
                db=db,
                id_utilisateur=user.id_utilisateur,
                id_document=None,  # nécessite que le champ accepte NULL
                message=f"Le document '{doc_title}' a été supprimé par {current_user.nom}.",
            )
    except Exception:
        # Si ta fonction n'accepte pas id_document=None, ignore la notif post-suppression
        pass

    return {"ok": True, "deleted_id": doc_id, "message": "Document deleted successfully"}


@router.get("/historique")
def get_document_history(db: Session = Depends(get_db)):
    """
    Historique robuste :
    - Pas de JOIN strict qui masque les entrées si le document ou l'utilisateur a été supprimé
    - Accès sécurisé aux attributs potentiellement None (poste, document, etc.)
    """
    history = (
        db.query(HistoriqueModification)
        .options(
            joinedload(HistoriqueModification.utilisateur),  # LEFT OUTER JOIN
            joinedload(HistoriqueModification.document),     # LEFT OUTER JOIN
        )
        .order_by(HistoriqueModification.date_action.desc())
        .all()
    )

    results = []
    for h in history:
        # document / user peuvent être None
        doc_obj = getattr(h, "document", None)
        user_obj = getattr(h, "utilisateur", None)

        titre = getattr(doc_obj, "titre", None) or "(document supprimé ou inconnu)"
        chemin = getattr(doc_obj, "chemin_fichier", None)
        user_nom = getattr(user_obj, "nom", None) or "(utilisateur inconnu)"

        # poste peut être absent selon ton modèle
        try:
            poste = getattr(getattr(user_obj, "poste", None), "nom_poste", None)
        except Exception:
            poste = None

        results.append({
            "id": getattr(h, "id", None),
            "titre": titre,
            "action": h.action,
            "user": user_nom,
            "poste": poste,
            "chemin_fichier": chemin,
            "date": h.date_action,
        })

    return results


@router.get("/{document_id}")
def get_document_by_id(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id_document == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    def safe_size(path: str) -> float:
        try:
            return round(os.path.getsize(path) / 1024, 2)
        except Exception:
            return 0.0

    tag_names = [tag.nom_tag for tag in doc.tags]

    return {
        "id": doc.id_document,
        "titre": doc.titre,
        "description": doc.description,
        "tags": tag_names,
        "category": doc.categorie.nom_categorie,
        "uploaded_by": doc.utilisateur.nom,
        "date": doc.date_upload,
        "size_kb": safe_size(doc.chemin_fichier),
        "chemin_fichier": doc.chemin_fichier,
    }