"""Tests para el servicio de respuestas."""

import pytest
from app.services.test.respuestas_service import RespuestasService
from app.models.respuesta import Respuesta, SesionTest


class TestRespuestasService:
    """Tests para RespuestasService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = RespuestasService()
    
    def test_registrar_respuesta_correcta(self, db, usuario, sesion_test, preguntas):
        """Debe registrar una respuesta correcta."""
        # La primera pregunta tiene opción A como correcta (index 0)
        pregunta = preguntas[0]
        
        respuesta = self.service.registrar(
            db,
            usuario_id=usuario.id,
            sesion_id=sesion_test.id,
            pregunta_id=pregunta.id,
            opcion_elegida=0,
            tiempo_respuesta=5.5
        )
        
        assert respuesta.correcta == True
        assert respuesta.opcion_elegida == 0
        assert respuesta.tiempo_respuesta == 5.5
    
    def test_registrar_respuesta_incorrecta(self, db, usuario, sesion_test, preguntas):
        """Debe registrar una respuesta incorrecta."""
        pregunta = preguntas[0]  # Opción correcta es la 0
        
        respuesta = self.service.registrar(
            db,
            usuario_id=usuario.id,
            sesion_id=sesion_test.id,
            pregunta_id=pregunta.id,
            opcion_elegida=1,  # Incorrecta
            tiempo_respuesta=3.0
        )
        
        assert respuesta.correcta == False
        assert respuesta.opcion_elegida == 1
    
    def test_registrar_actualiza_respuesta_existente(self, db, usuario, sesion_test, preguntas):
        """Si ya existe respuesta para la pregunta, la actualiza."""
        pregunta = preguntas[0]
        
        # Primera respuesta
        self.service.registrar(
            db, usuario.id, sesion_test.id, pregunta.id, opcion_elegida=1
        )
        
        # Segunda respuesta (cambio de opinión)
        respuesta = self.service.registrar(
            db, usuario.id, sesion_test.id, pregunta.id, opcion_elegida=0
        )
        
        # Verificar que solo hay una respuesta
        total = db.query(Respuesta).filter(
            Respuesta.sesion_id == sesion_test.id,
            Respuesta.pregunta_id == pregunta.id
        ).count()
        
        assert total == 1
        assert respuesta.opcion_elegida == 0
        assert respuesta.correcta == True
    
    def test_registrar_pregunta_inexistente(self, db, usuario, sesion_test):
        """Debe lanzar error si la pregunta no existe."""
        with pytest.raises(ValueError, match="Pregunta no encontrada"):
            self.service.registrar(
                db, usuario.id, sesion_test.id, pregunta_id=99999, opcion_elegida=0
            )
    
    def test_finalizar_sesion(self, db, usuario, sesion_test, preguntas):
        """Debe finalizar la sesión y calcular puntuación."""
        # Registrar algunas respuestas: 3 correctas, 2 incorrectas
        for i, pregunta in enumerate(preguntas):
            # Las preguntas 0,1,2,3 tienen correcta en su índice respectivo
            # Respondemos 0 a todas, así que solo la primera es correcta
            self.service.registrar(
                db, usuario.id, sesion_test.id, pregunta.id, opcion_elegida=0
            )
        
        resultado = self.service.finalizar_sesion(db, sesion_test.id)
        
        assert resultado["sesion_id"] == sesion_test.id
        assert resultado["total_preguntas"] == 5
        assert resultado["correctas"] == 1  # Solo la primera
        assert resultado["puntuacion"] == 20.0  # 1/5 * 100
        
        # Verificar que la sesión está marcada como completada
        sesion = db.query(SesionTest).filter(SesionTest.id == sesion_test.id).first()
        assert sesion.completado == True
    
    def test_finalizar_sesion_inexistente(self, db):
        """Debe lanzar error si la sesión no existe."""
        with pytest.raises(ValueError, match="Sesión no encontrada"):
            self.service.finalizar_sesion(db, 99999)
    
    def test_obtener_historial(self, db, usuario, tema):
        """Debe devolver el historial de tests completados."""
        # Crear varias sesiones completadas
        for i in range(3):
            sesion = SesionTest(
                usuario_id=usuario.id,
                tema_id=tema.id,
                config={},
                puntuacion=70 + i * 10,
                completado=True
            )
            db.add(sesion)
        
        # Una sesión no completada (no debe aparecer)
        sesion_incompleta = SesionTest(
            usuario_id=usuario.id,
            tema_id=tema.id,
            config={},
            completado=False
        )
        db.add(sesion_incompleta)
        db.commit()
        
        historial = self.service.obtener_historial(db, usuario.id, limite=10)
        
        assert len(historial) == 3
        for item in historial:
            assert "sesion_id" in item
            assert "puntuacion" in item
            assert "fecha" in item
    
    def test_obtener_historial_respeta_limite(self, db, usuario, tema):
        """Debe respetar el límite de resultados."""
        for i in range(5):
            sesion = SesionTest(
                usuario_id=usuario.id,
                tema_id=tema.id,
                config={},
                puntuacion=70,
                completado=True
            )
            db.add(sesion)
        db.commit()
        
        historial = self.service.obtener_historial(db, usuario.id, limite=2)
        
        assert len(historial) == 2
    
    def test_estadisticas_por_tema(self, db, usuario, tema, preguntas, sesion_test):
        """Debe calcular estadísticas por tema."""
        # Registrar respuestas: 2 correctas de 4
        self.service.registrar(db, usuario.id, sesion_test.id, preguntas[0].id, 0)  # Correcta
        self.service.registrar(db, usuario.id, sesion_test.id, preguntas[1].id, 1)  # Correcta
        self.service.registrar(db, usuario.id, sesion_test.id, preguntas[2].id, 0)  # Incorrecta
        self.service.registrar(db, usuario.id, sesion_test.id, preguntas[3].id, 0)  # Incorrecta
        
        estadisticas = self.service.estadisticas_por_tema(db, usuario.id)
        
        assert len(estadisticas) >= 1
        
        # Buscar el tema de prueba
        stat_tema = next((s for s in estadisticas if s["tema_id"] == tema.id), None)
        assert stat_tema is not None
        assert stat_tema["total_respuestas"] == 4
        assert stat_tema["correctas"] == 2
        assert stat_tema["porcentaje"] == 50.0