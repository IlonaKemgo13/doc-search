from fastapi import Depends, APIRouter, HTTPException
from utils.token_helper import get_current_user
from models.user_model import User
from sqlalchemy.orm import Session, joinedload
from auth.auth_controller import get_db
from schemas.user_schema import UserUpdate
from auth.auth_service import hash_password

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/all")
def get_all_users(db:Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(User).options(joinedload(User.poste)).all()

@router.put("/update/{user_id}")
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id_utilisateur == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.nom = user_update.nom
    user.email = user_update.email
    user.role = user_update.role
    user.poste_id = user_update.poste_id

    
    db.commit()
    db.refresh(user)
    return {"message": "User updated successfully"}

@router.delete("/delete/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id_utilisateur == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}