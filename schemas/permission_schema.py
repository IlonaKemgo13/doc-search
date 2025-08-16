from pydantic import BaseModel
from typing import List

class UtilisateurDocPErmissionOut(BaseModel):
    id_utilisateur: int
    id_document: int
    id_permission: List[int]
    
    class Config:
        orm_mode = True