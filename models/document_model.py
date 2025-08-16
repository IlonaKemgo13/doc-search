from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Document(Base):
    __tablename__ = "document"

    id_document = Column(Integer, primary_key=True, index=True)
    titre = Column(String(255))
    description = Column(Text)
    chemin_fichier = Column(String(255))
    type_fichier = Column(String(50))
    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id_utilisateur"))
    id_categorie = Column(Integer, ForeignKey("categorie.id_categorie"))
    date_upload = Column(DateTime, default=datetime.utcnow)

    utilisateur = relationship("User", back_populates="document")
    categorie = relationship("Categorie", back_populates="document")
    document_tag = relationship("DocumentTag", back_populates="document", cascade="all, delete-orphan", passive_deletes=True)
    historique_modification = relationship("HistoriqueModification", back_populates="document", passive_deletes=True)
    
    @property
    def tags(self):
        return [dt.tag for dt in self.document_tag]