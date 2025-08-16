from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from database import Base

class Poste(Base):
    __tablename__ = "poste"

    poste_id = Column(Integer, primary_key=True, index=True)
    nom_poste = Column(String(100), nullable=False)
    description = Column(Text)

    utilisateur = relationship("User", back_populates="poste")