from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Temario(Base):
    __tablename__ = "temarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    temas = relationship("Tema", back_populates="temario")


class Tema(Base):
    __tablename__ = "temas"

    id = Column(Integer, primary_key=True, index=True)
    temario_id = Column(Integer, ForeignKey("temarios.id"), nullable=False)
    numero = Column(Integer, nullable=False)
    titulo = Column(String, nullable=False)
    conceptos_clave = Column(JSONB)
    orden = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    temario = relationship("Temario", back_populates="temas")
    preguntas = relationship("Pregunta", back_populates="tema")