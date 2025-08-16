from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
from enum import Enum
from schemas.user_schema import RoleEnum



    
class User(Base):
    __tablename__ = "utilisateur"

    id_utilisateur = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    mot_de_pass = Column(String(200), nullable=False)
    poste_id = Column(Integer, ForeignKey("poste.poste_id"))
    role = Column(SqlEnum(RoleEnum), nullable=False, default=RoleEnum.admin)
    date_creation = Column(DateTime, default=datetime.utcnow)


    poste = relationship("Poste", back_populates="utilisateur")
    document = relationship("Document", back_populates="utilisateur")
    historique_modification = relationship("HistoriqueModification", back_populates="utilisateur")
    notification = relationship("Notification", back_populates="utilisateur", cascade= "all, delete-orphan")
