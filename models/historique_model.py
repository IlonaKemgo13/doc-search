from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class HistoriqueModification(Base):
    __tablename__ = "historique_modification"

    id_historique = Column(Integer, primary_key=True, index=True)
    id_document = Column(Integer, ForeignKey("document.id_document", ondelete="SET NULL"), nullable=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id_utilisateur"))
    action = Column(String(50)) 
    date_action = Column(DateTime, default=datetime.utcnow)
    
    document = relationship("Document", back_populates = "historique_modification")
    utilisateur = relationship("User", back_populates="historique_modification")