from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from database import SessionLocal
from models.user_model import User
from auth.auth_service import SECRET_KEY, ALGORITHM

oauth2_scheme = HTTPBearer()

#Get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Get current user from token
def get_current_user(token: HTTPAuthorizationCredentials = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id_utilisateur == int(user_id)).first()
    if user is None:
        raise credentials_exception
    return user