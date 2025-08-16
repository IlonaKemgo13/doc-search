from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum

class RoleEnum(str, Enum):
    admin = "admin"
    editor = "editor"
    reader = "reader"

class UserCreate(BaseModel):
    nom: str
    email: EmailStr
    mot_de_pass: str
    poste_id: Optional[int]
    role: RoleEnum 

class UserLogin(BaseModel):
    identifier: str
    mot_de_pass: str

class UserOut(BaseModel):
    id_utilisateur: int
    nom: str
    email: EmailStr
    poste_id: Optional[int]

    class Config:
        orm_mode = True
        
class PasswordChange(BaseModel):
    old_password: str
    new_password: str
    
class UserUpdate(BaseModel):
    nom: Optional[str]
    email: Optional[EmailStr]
    poste_id: Optional[int]
    role: RoleEnum 
    
    class Config:
        orm_mode = True
