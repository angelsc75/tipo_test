from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Pregunta(Base):
    __tablename__ = "preguntas"

    id = Column(Integer, primary_key=True, index=True)
    tema_id = Column(Integer, ForeignKey("temas.id"), nullable=False)
    contenido = Column(JSONB, nullable=False)
    estado = Column(String, default="pendiente")  # pendiente, aprobada, rechazada
    validacion_llm = Column(JSONB, nullable=True)  # resultado de la validación
    activa = Column(Boolean, default=False)  # solo True si estado = aprobada
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tema = relationship("Tema", back_populates="preguntas")
    respuestas = relationship("Respuesta", back_populates="pregunta")
    reportes = relationship("Reporte", back_populates="pregunta")


class Reporte(Base):
    __tablename__ = "reportes"

    id = Column(Integer, primary_key=True, index=True)
    pregunta_id = Column(Integer, ForeignKey("preguntas.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    comentario = Column(String, nullable=True)
    estado = Column(String, default="pendiente")  # pendiente, revisado, resuelto
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pregunta = relationship("Pregunta", back_populates="reportes")
    usuario = relationship("Usuario", back_populates="reportes")