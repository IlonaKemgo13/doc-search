from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class DocumentTag(Base):
    __tablename__ = "document_tag"

    id_document = Column(Integer, ForeignKey("document.id_document", ondelete="CASCADE"), primary_key=True)
    id_tag = Column(Integer, ForeignKey("tag.id_tag", ondelete="CASCADE"), primary_key=True)

    tag = relationship("Tag", back_populates="document_tag", passive_deletes=True)
    document = relationship("Document", back_populates="document_tag", passive_deletes=True)