from sqlalchemy import Column, Integer, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Notification(Base):
    __tablename__ = "notification"

    id_notification = Column(Integer, primary_key=True, index=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id_utilisateur"))
    id_document = Column(Integer, ForeignKey("document.id_document"))
    message = Column(Text)
    date_notification = Column(DateTime, default=datetime.utcnow)
    lecture = Column(Boolean, default=False)
    
    utilisateur = relationship("User", back_populates="notification")