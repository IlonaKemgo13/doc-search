from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import SessionLocal
from models.user_model import User
from schemas.user_schema import UserCreate, UserLogin
from auth.auth_service import hash_password, verify_password, create_access_token

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def register_user(user_data: UserCreate, db: Session):
    user_exist = db.query(User).filter(User.email == user_data.email).first()
    if user_exist:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pw = hash_password(user_data.mot_de_pass)
    new_user = User(
        nom=user_data.nom,
        email=user_data.email,
        mot_de_pass=hashed_pw,
        poste_id=user_data.poste_id,
        role=user_data.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def login_user(login_data: UserLogin, db: Session):
    user = db.query(User).filter(or_(User.email == login_data.identifier, User.nom == login_data.identifier)).first()
    if not user or not verify_password(login_data.mot_de_pass, user.mot_de_pass):
        raise HTTPException(status_code=401, detail="Invalid username/email or password")
    
    token_data = {"sub": str(user.id_utilisateur)}
    token = create_access_token(token_data)
    return {"access_token": token, "token_type": "bearer", "id_utilisateur": user.id_utilisateur,"nom": user.nom, "role": user.role}

print(User.__table__)