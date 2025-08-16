from sqlalchemy.orm import Session
from models.notification_model import Notification
from datetime import datetime

def create_notification(db: Session, id_utilisateur: int, message: str, id_document: int = None):
    notification = Notification(
        id_utilisateur = id_utilisateur,
        id_document = id_document,
        message = message,
        )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification