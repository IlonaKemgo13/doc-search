from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base
from sqlalchemy.orm import relationship
class Categorie(Base):
    __tablename__ = "categorie"
    id_categorie = Column(Integer, primary_key=True, index=True)
    nom_categorie = Column(String(100), nullable=False)
    description = Column(String(255), nullable=False)
    parent_id = Column(Integer, ForeignKey("categorie.id_categorie"), nullable=True)
   
    subcategories = relationship("Categorie", backref="parent",  remote_side=[id_categorie])
    
    document = relationship("Document", back_populates="categorie")