from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class UtilisateurDocPermission(Base):
    __tablename__ = "utilisateur_doc_permission"

    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id_utilisateur"), primary_key=True)
    id_document = Column(Integer, ForeignKey("document.id_document"), primary_key=True)
    id_permission = Column(Integer, ForeignKey("permission.id_permission"))

    permission = relationship("Permission", back_populates="utilisateur_permissions")