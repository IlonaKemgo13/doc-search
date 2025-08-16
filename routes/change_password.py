from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas.user_schema import PasswordChange
from utils.token_helper import get_current_user
from models.user_model import User
from auth.auth_controller import get_db
from passlib.context import CryptContext

router = APIRouter(prefix="/users", tags=["UserPassword"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/change_password")
def change_password(
    passwords: PasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id_utilisateur == current_user.id_utilisateur).first()
    if not pwd_context.verify(passwords.old_password, user.mot_de_pass):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    user.mot_de_pass = pwd_context.hash(passwords.new_password)
    db.commit()
    return {"message": "Password changed successfully"}