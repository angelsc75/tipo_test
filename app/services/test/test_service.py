"""Coordinador de servicios de test."""

from sqlalchemy.orm import Session
from typing import List, Optional

from .preguntas_service import PreguntasService
from .respuestas_service import RespuestasService
from app.models.pregunta import Pregunta
from app.schemas.respuesta import SesionTestCreate


class TestService:
    """Servicio principal que coordina todas las operaciones de tests."""
    
    def __init__(self):
        self.preguntas = PreguntasService()
        self.respuestas = RespuestasService()
    
    # Métodos de preguntas
    def obtener_preguntas_tema(
        self,
        db: Session,
        tema_id: int,
        num_preguntas: int = 10,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas de un tema."""
        return self.preguntas.obtener_por_tema(db, tema_id, num_preguntas, usuario_id)
    
    def obtener_preguntas_bloque(
        self,
        db: Session,
        bloque_id: int,
        num_preguntas: int = 10,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas de un bloque."""
        return self.preguntas.obtener_por_bloque(db, bloque_id, num_preguntas, usuario_id)
    
    def obtener_preguntas_temario(
        self,
        db: Session,
        temario_id: int,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas para un simulacro de temario completo."""
        return self.preguntas.obtener_por_temario(db, temario_id, usuario_id)
    
    # Métodos de sesión y respuestas
    def crear_sesion(
        self,
        db: Session,
        usuario_id: int,
        sesion_data: SesionTestCreate
    ):
        """Crea una nueva sesión de test."""
        return self.respuestas.crear_sesion(db, usuario_id, sesion_data)
    
    def registrar_respuesta(
        self,
        db: Session,
        usuario_id: int,
        sesion_id: int,
        pregunta_id: int,
        opcion_elegida: int,
        tiempo_respuesta: Optional[float] = None
    ):
        """Registra la respuesta de un usuario."""
        return self.respuestas.registrar(
            db, usuario_id, sesion_id, pregunta_id, opcion_elegida, tiempo_respuesta
        )
    
    def finalizar_sesion(self, db: Session, sesion_id: int) -> dict:
        """Finaliza un test y calcula resultados."""
        return self.respuestas.finalizar_sesion(db, sesion_id)
    
    def obtener_historial(
        self,
        db: Session,
        usuario_id: int,
        limite: int = 10
    ) -> List[dict]:
        """Obtiene el historial de tests de un usuario."""
        return self.respuestas.obtener_historial(db, usuario_id, limite)
    
    def estadisticas_por_tema(
        self,
        db: Session,
        usuario_id: int,
        bloque_id: Optional[int] = None
    ) -> List[dict]:
        """Obtiene estadísticas de acierto por tema."""
        return self.respuestas.estadisticas_por_tema(db, usuario_id, bloque_id)


# Instancia global
test_service = TestService()