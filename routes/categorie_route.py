# routes/categorie_route.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import os

from database import get_db
from models.categorie_model import Categorie
from models.document_model import Document
from models.user_model import User
from schemas.categorie_schema import CategorieCreate, CategorieOut
from utils.categorie_helper import (
    count_documents_including_subcategories,
    count_subcategories,
)

router = APIRouter(prefix="/categories", tags=["Categories"])

# Dossier d'upload (à adapter si besoin)
BASE_UPLOAD_DIR = "uploaded_docs"


def _resolve_path(path: str | None) -> str | None:
    """
    Convertit un chemin éventuellement relatif en chemin absolu utilisable par os.path.
    - Retourne le chemin tel quel s'il est déjà absolu.
    - Prend en charge les chemins relatifs avec/sans 'uploaded_docs/'.
    """
    if not path:
        return None

    # Déjà absolu ?
    if os.path.isabs(path):
        return path

    # Commence déjà par le dossier d'upload
    if path.startswith(BASE_UPLOAD_DIR + os.sep) or path.startswith(BASE_UPLOAD_DIR + "/"):
        return os.path.abspath(path)

    # Sinon, préfixer par le dossier d'upload
    return os.path.abspath(os.path.join(BASE_UPLOAD_DIR, path))


def _safe_size_kb(file_path: str | None) -> float:
    """
    Renvoie la taille du fichier en KB sans lever d'exception si le fichier est manquant.
    """
    try:
        resolved = _resolve_path(file_path)
        if resolved and os.path.exists(resolved):
            return round(os.path.getsize(resolved) / 1024, 2)
    except Exception:
        pass
    return 0.0


@router.get("", response_model=List[CategorieOut])
def get_categories(
    db: Session = Depends(get_db),
    include_count: bool = Query(False),
):
    categories = db.query(Categorie).filter(Categorie.parent_id == None).all()
    if include_count:
        return [
            CategorieOut(
                id_categorie=c.id_categorie,
                nom_categorie=c.nom_categorie,
                description=c.description,
                document_count=count_documents_including_subcategories(db, c.id_categorie),
                sub_categorie_count=count_subcategories(db, c.id_categorie),
            )
            for c in categories
        ]
    else:
        return categories


@router.post("/", response_model=CategorieOut)
def create_categorie(categorie: CategorieCreate, db: Session = Depends(get_db)):
    print("Received POST to /categories/ with:", categorie)
    existing = (
        db.query(Categorie)
        .filter(Categorie.nom_categorie == categorie.nom_categorie)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists.")

    new_cat = Categorie(
        nom_categorie=categorie.nom_categorie,
        description=categorie.description,
        parent_id=categorie.parent_id,
    )
    db.add(new_cat)
    db.commit()
    db.refresh(new_cat)
    return new_cat


@router.get("/{categorie_id}/documents")
def get_documents_by_categorie(categorie_id: int, db: Session = Depends(get_db)):
    """
    Renvoie les documents d'une catégorie avec des champs compatibles front :
      id, titre, uploaded_by, date, chemin_fichier, size_kb, description, tags
    Le calcul de size_kb est robuste (pas d'exception si le fichier est manquant
    ou si le chemin est relatif).
    """
    # (Facultatif) vérifier l'existence de la catégorie
    cat = db.query(Categorie).filter(Categorie.id_categorie == categorie_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Catégorie introuvable")

    documents = (
        db.query(Document)
        .join(User, Document.id_utilisateur == User.id_utilisateur)
        .filter(Document.id_categorie == categorie_id)
        .order_by(Document.date_upload.desc())
        .all()
    )

    result = []
    for doc in documents:
        # Certaines structures de tags varient selon ton modèle.
        # On essaie d'être tolérant :
        try:
            # cas où la relation s'appelle 'document_tag' (DocumentTag) → doc_tag.tag.nom_tag
            tags_list = [dt.tag.nom_tag for dt in getattr(doc, "document_tag", [])]
        except Exception:
            # fallback : si tu as une relation directe 'tags'
            try:
                tags_list = [t.nom_tag for t in getattr(doc, "tags", [])]
            except Exception:
                tags_list = []

        result.append(
            {
                "id": doc.id_document,
                "titre": doc.titre,
                "description": doc.description,
                "chemin_fichier": doc.chemin_fichier,  # le front construit l'URL
                "size_kb": _safe_size_kb(doc.chemin_fichier),
                "uploaded_by": getattr(doc.utilisateur, "nom", None),
                "date": doc.date_upload,
                "tags": tags_list,
            }
        )

    return result


@router.get("/{categorie_id}/subcategories")
def get_subcategories(categorie_id: int, db: Session = Depends(get_db)):
    subcategories = (
        db.query(Categorie).filter(Categorie.parent_id == categorie_id).all()
    )
    return [
        {
            "id_categorie": sub.id_categorie,
            "nom_categorie": sub.nom_categorie,
            "description": sub.description,
        }
        for sub in subcategories
    ]