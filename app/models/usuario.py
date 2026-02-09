from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nombre = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    temario_id = Column(Integer, ForeignKey("temarios.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    temario = relationship("Temario")
    respuestas = relationship("Respuesta", back_populates="usuario")
    sesiones = relationship("SesionTest", back_populates="usuario")
    reportes = relationship("Reporte", back_populates="usuario")