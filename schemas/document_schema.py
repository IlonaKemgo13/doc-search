from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentCreate(BaseModel):
    titre: str
    description: str
    id_categorie: int

class DocumentOut(BaseModel):
    id_document: int
    titre: str
    description: str
    chemin_fichier: str
    id_categorie: int
    date_creation: datetime

    class Config:
        orm_mode = True
        
class RecentDocumentOut(BaseModel):
    id_document: int
    titre: str
    size_kb: float
    nom_categorie: str
    date_creation: datetime
    chemin_ficjier: str

    class Config:
        orm_mode = True
        
