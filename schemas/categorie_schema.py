from pydantic import BaseModel
from typing import Optional

class CategorieCreate(BaseModel):
    nom_categorie: str
    description: str
    parent_id: Optional[int] = None


class CategorieOut(BaseModel):
    id_categorie: int
    nom_categorie: str
    description: Optional[str] = None
    document_count: Optional[int] = 0
    sub_categorie_count: Optional[int] = 0

    class Config:
        orm_mode = True