from sqlalchemy.orm import Session
from models.categorie_model import Categorie
from models.document_model import Document

def get_all_subcategory_ids(db: Session, parent_id: int):
    ids = [parent_id]
    queue = [parent_id]
    
    while queue:
        current = queue.pop(0)
        children = db.query(Categorie).filter(Categorie.parent_id == current).all()
        for child in children:
            ids.append(child.id_categorie)
            queue.append(child.id_categorie)
    return ids


def count_documents_including_subcategories(db: Session, category_id: int) -> int:
    category_ids = get_all_subcategory_ids(db, category_id)
    return db.query(Document).filter(Document.id_categorie.in_(category_ids)).count()

def count_subcategories(db: Session, parent_id:int) -> int:
   count = db.query(Categorie).filter(Categorie.parent_id == parent_id).count()
   print(f"SubCategories found for parent_id{parent_id}: {count}")
   return count