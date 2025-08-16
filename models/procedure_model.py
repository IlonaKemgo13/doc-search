from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Procedure(Base):
    __tablename__ = "procedures"

    id_procedure = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    created_by = Column(Integer, ForeignKey("utilisateur.id_utilisateur"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)