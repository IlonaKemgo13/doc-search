from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Tag(Base):
    __tablename__ = "tag"

    id_tag = Column(Integer, primary_key=True, index=True)
    nom_tag = Column(String(100), nullable=False)

    document_tag = relationship("DocumentTag", back_populates="tag")