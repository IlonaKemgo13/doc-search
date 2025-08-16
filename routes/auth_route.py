from fastapi import Depends, APIRouter, HTTPException
from utils.token_helper import get_current_user
from models.user_model import User
from sqlalchemy.orm import Session, joinedload
from auth.auth_controller import get_db, register_user, login_user
from schemas.user_schema import UserCreate, UserLogin,UserOut

router = APIRouter(prefix="/auth", tags=["Authentification"])

@router.post("/register", response_model=UserOut)
def register(user: UserCreate, db:Session = Depends(get_db)):
    return register_user(user, db)

@router.post("/login")
def login(user: UserLogin, db:Session = Depends(get_db)):
    return login_user(user, db)

@router.get("/me")
def read_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id_utilisateur,
        "name": current_user.nom,
        "email": current_user.email,
        "poste": current_user.poste_id,
        "role": current_user.role
    }

