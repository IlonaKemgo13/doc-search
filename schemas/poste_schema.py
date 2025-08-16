from pydantic import BaseModel

class PosteOut(BaseModel):
    poste_id: int
    nom_poste: str
    description: str

    class Config:
        orm_mode = True
        
class PosteCreate(BaseModel):
    nom_poste: str
    description: str