from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class Respuesta(Base):
    __tablename__ = "respuestas"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    pregunta_id = Column(Integer, ForeignKey("preguntas.id"), nullable=False)
    sesion_id = Column(Integer, ForeignKey("sesiones_test.id"), nullable=False)
    opcion_elegida = Column(Integer, nullable=False)
    correcta = Column(Boolean, nullable=False)
    tiempo_respuesta = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship("Usuario", back_populates="respuestas")
    pregunta = relationship("Pregunta", back_populates="respuestas")
    sesion = relationship("SesionTest", back_populates="respuestas")


  
class SesionTest(Base):
    __tablename__ = "sesiones_test"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    temario_id = Column(Integer, ForeignKey("temarios.id"), nullable=True)
    bloque_id = Column(Integer, ForeignKey("bloques.id"), nullable=True)
    tema_id = Column(Integer, ForeignKey("temas.id"), nullable=True)
    config = Column(JSONB)
    puntuacion = Column(Float)
    completado = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship("Usuario", back_populates="sesiones")
    respuestas = relationship("Respuesta", back_populates="sesion")