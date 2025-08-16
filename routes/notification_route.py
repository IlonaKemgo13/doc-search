from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models.notification_model import Notification
from database import get_db
from schemas.notification_schema import NotificationOut
from utils.token_helper import get_current_user
from models.user_model import User


router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("/", response_model=list[NotificationOut])
def get_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Notification)
        .filter(Notification.id_utilisateur == current_user.id_utilisateur)
        .order_by(Notification.date_notification.desc())
        .all()
    )
    

@router.post("/mark-read/{id_notification}")
def mark_as_read(id_notification: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    notif = db.query(Notification).filter(
        Notification.id_notification == id_notification, 
        Notification.id_utilisateur == current_user.id_utilisateur
    ).first()
    
    if notif: 
        notif.lecture = True
        db.commit()
        return {
            "message": "Notification marked as read"
        }
    return{
        "error": "Notification not found"
    }
    
