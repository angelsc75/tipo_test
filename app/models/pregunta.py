from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Pregunta(Base):
    __tablename__ = "preguntas"

    id = Column(Integer, primary_key=True, index=True)
    tema_id = Column(Integer, ForeignKey("temas.id"), nullable=False)
    contenido = Column(JSONB, nullable=False)
    activa = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tema = relationship("Tema", back_populates="preguntas")
    respuestas = relationship("Respuesta", back_populates="pregunta")