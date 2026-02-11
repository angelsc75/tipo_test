"""Tests para el servicio de preguntas."""

import pytest
from app.services.test.preguntas_service import PreguntasService
from app.models.tema import Temario

class TestPreguntasService:
    """Tests para PreguntasService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = PreguntasService()
    
    def test_obtener_por_tema_devuelve_preguntas(self, db, tema, preguntas):
        """Debe devolver preguntas del tema solicitado."""
        resultado = self.service.obtener_por_tema(db, tema.id, num_preguntas=3)
        
        assert len(resultado) == 3
        for p in resultado:
            assert p.tema_id == tema.id
            assert p.activa == True
    
    def test_obtener_por_tema_respeta_limite(self, db, tema, preguntas):
        """Debe respetar el número máximo de preguntas."""
        resultado = self.service.obtener_por_tema(db, tema.id, num_preguntas=2)
        
        assert len(resultado) == 2
    
    def test_obtener_por_tema_devuelve_todas_si_hay_menos(self, db, tema, preguntas):
        """Si hay menos preguntas que el límite, devuelve todas."""
        resultado = self.service.obtener_por_tema(db, tema.id, num_preguntas=100)
        
        assert len(resultado) == 5  # Solo hay 5 preguntas
    
    def test_obtener_por_tema_sin_preguntas(self, db, tema):
        """Devuelve lista vacía si no hay preguntas."""
        resultado = self.service.obtener_por_tema(db, tema.id, num_preguntas=5)
        
        assert resultado == []
    
    def test_obtener_por_tema_excluye_recientes(self, db, tema, preguntas, usuario, sesion_test):
        """Debe excluir preguntas respondidas recientemente si hay suficientes."""
        from app.models.respuesta import Respuesta
        
        # Simular que el usuario respondió las primeras 3 preguntas
        for i in range(3):
            respuesta = Respuesta(
                usuario_id=usuario.id,
                sesion_id=sesion_test.id,
                pregunta_id=preguntas[i].id,
                opcion_elegida=0,
                correcta=True
            )
            db.add(respuesta)
        db.commit()
        
        # Pedir solo 2 preguntas (hay 2 no respondidas)
        resultado = self.service.obtener_por_tema(
            db, tema.id, num_preguntas=2, usuario_id=usuario.id
        )
        
        # Debería devolver las 2 no respondidas
        assert len(resultado) == 2
        ids_resultado = [p.id for p in resultado]
        assert preguntas[0].id not in ids_resultado
        assert preguntas[1].id not in ids_resultado
        assert preguntas[2].id not in ids_resultado
    
    def test_obtener_por_bloque_devuelve_preguntas(self, db, bloque, tema, preguntas):
        """Debe devolver preguntas del bloque solicitado."""
        resultado = self.service.obtener_por_bloque(db, bloque.id, num_preguntas=3)
        
        assert len(resultado) == 3
        for p in resultado:
            assert p.activa == True
    
    def test_obtener_por_bloque_sin_temas(self, db, bloque):
        """Devuelve lista vacía si el bloque no tiene temas con preguntas."""
        # Bloque existe pero sin temas/preguntas
        resultado = self.service.obtener_por_bloque(db, bloque.id, num_preguntas=5)
        
        assert resultado == []
    
    def test_obtener_por_temario(self, db, temario, bloque, bloque2, tema, tema2, preguntas, preguntas_bloque2):
        """Debe devolver preguntas según config_examen del temario."""
        resultado = self.service.obtener_por_temario(db, temario.id)
        
        # config_examen pide 5 del bloque 1 + 5 del bloque 2 = 10
        assert len(resultado) == 10
    
    def test_obtener_por_temario_sin_config(self, db):
        """Debe lanzar error si el temario no tiene config_examen."""
        temario_sin_config = Temario(
            nombre="Sin config",
            descripcion="Test"
        )
        db.add(temario_sin_config)
        db.commit()
        
        with pytest.raises(ValueError, match="sin configuración"):
            self.service.obtener_por_temario(db, temario_sin_config.id)
    
    def test_obtener_por_temario_inexistente(self, db):
        """Debe lanzar error si el temario no existe."""
        with pytest.raises(ValueError):
            self.service.obtener_por_temario(db, 99999)



