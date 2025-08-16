from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Permission(Base):
    __tablename__ = "permission"

    id_permission = Column(Integer, primary_key=True, index=True)
    nom_permission = Column(String(50), nullable=False)

    utilisateur_permissions = relationship("UtilisateurDocPermission", back_populates="permission")