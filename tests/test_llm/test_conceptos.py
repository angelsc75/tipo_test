"""Tests para el servicio de conceptos."""

import pytest
from unittest.mock import Mock, patch
from app.services.llm.conceptos_service import ConceptosService


class TestConceptosService:
    """Tests para ConceptosService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = ConceptosService()
    
    @patch.object(ConceptosService, '__init__', lambda x: None)
    def test_extraer_conceptos_respuesta_valida(self):
        """Debe parsear correctamente la respuesta de OpenAI."""
        service = ConceptosService()
        
        # Mock de la respuesta de OpenAI
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "analisis": {
                "num_epigrafes": 2,
                "epigrafes": ["Constitución", "Derechos"]
            },
            "conceptos_por_epigrafe": {
                "Constitución": ["art. 1", "art. 2"],
                "Derechos": ["fundamentales", "deberes"]
            },
            "total_conceptos": 4,
            "conceptos": ["art. 1", "art. 2", "fundamentales", "deberes"]
        }
        '''
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        resultado = service.extraer(
            "La Constitución Española",
            nombre_bloque="Organización",
            nombre_temario="TAI"
        )
        
        assert resultado["total_conceptos"] == 4
        assert len(resultado["conceptos"]) == 4
        assert "art. 1" in resultado["conceptos"]
    
    @patch.object(ConceptosService, '__init__', lambda x: None)
    def test_extraer_conceptos_limpia_markdown(self):
        """Debe limpiar respuesta con formato markdown."""
        service = ConceptosService()
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''```json
        {
            "analisis": {"num_epigrafes": 1, "epigrafes": ["Test"]},
            "conceptos_por_epigrafe": {"Test": ["concepto1"]},
            "total_conceptos": 1,
            "conceptos": ["concepto1"]
        }
````'''
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        resultado = service.extraer("Tema test")
        
        assert resultado["total_conceptos"] == 1
        assert resultado["conceptos"] == ["concepto1"]
    
    @patch.object(ConceptosService, '__init__', lambda x: None)
    def test_extraer_conceptos_error_json(self):
        """Debe lanzar error si la respuesta no es JSON válido."""
        service = ConceptosService()
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Esto no es JSON"
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        with pytest.raises(ValueError, match="JSON válido"):
            service.extraer("Tema test")
    
    def test_construir_contexto_auxiliar_administrativo(self):
        """Debe construir contexto para Auxiliar Administrativo."""
        contexto = self.service._construir_contexto(
            nombre_temario="Auxiliar Administrativo del Estado",
            nombre_bloque="Organización pública"
        )
        
        assert "nivel C2" in contexto
        assert "Organización" in contexto or "organización" in contexto.lower()
    
    def test_construir_contexto_tai_tecnico(self):
        """Debe construir contexto para TAI técnico."""
        contexto = self.service._construir_contexto(
            nombre_temario="Técnico Auxiliar de Informática",
            nombre_bloque="Desarrollo de sistemas"
        )
        
        assert "nivel C1" in contexto
        assert "Desarrollo" in contexto or "programación" in contexto.lower()
    
    def test_construir_contexto_sin_temario(self):
        """Debe devolver contexto vacío sin temario."""
        contexto = self.service._construir_contexto(
            nombre_temario=None,
            nombre_bloque=None
        )
        
        assert contexto == ""