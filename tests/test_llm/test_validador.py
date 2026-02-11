"""Tests para el servicio de validación de preguntas."""

import pytest
from unittest.mock import Mock, patch
from app.services.llm.validador_service import ValidadorService


class TestValidadorService:
    """Tests para ValidadorService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = ValidadorService()
    
    @patch.object(ValidadorService, '__init__', lambda x: None)
    def test_validar_pregunta_valida(self):
        """Debe parsear correctamente respuesta válida."""
        service = ValidadorService()
        
        mock_response = Mock()
        mock_response.content = [Mock()]
        mock_response.content[0].text = '''
        {
            "valida": true,
            "confianza": 0.95,
            "problemas": [],
            "sugerencias": ["Podrías añadir más contexto"]
        }
        '''
        
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        service.anthropic_client = mock_client
        
        pregunta = {
            "enunciado": "¿Test?",
            "opciones": [{"texto": "A", "correcta": True}]
        }
        
        resultado = service.validar(pregunta, "Tema test")
        
        assert resultado["valida"] == True
        assert resultado["confianza"] == 0.95
        assert resultado["problemas"] == []
    
    @patch.object(ValidadorService, '__init__', lambda x: None)
    def test_validar_pregunta_invalida(self):
        """Debe detectar pregunta inválida."""
        service = ValidadorService()
        
        mock_response = Mock()
        mock_response.content = [Mock()]
        mock_response.content[0].text = '''
        {
            "valida": false,
            "confianza": 0.3,
            "problemas": ["La respuesta correcta es incorrecta"],
            "sugerencias": []
        }
        '''
        
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        service.anthropic_client = mock_client
        
        pregunta = {
            "enunciado": "¿Test?",
            "opciones": [{"texto": "A", "correcta": True}]
        }
        
        resultado = service.validar(pregunta, "Tema test")
        
        assert resultado["valida"] == False
        assert len(resultado["problemas"]) > 0
    
    @patch.object(ValidadorService, '__init__', lambda x: None)
    def test_validar_error_json_devuelve_default(self):
        """Debe devolver valores por defecto si falla el parseo."""
        service = ValidadorService()
        
        mock_response = Mock()
        mock_response.content = [Mock()]
        mock_response.content[0].text = "No es JSON válido"
        
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        service.anthropic_client = mock_client
        
        pregunta = {"enunciado": "Test", "opciones": []}
        
        resultado = service.validar(pregunta, "Tema")
        
        # Debe devolver valores por defecto, no lanzar error
        assert resultado["valida"] == True
        assert resultado["confianza"] == 0.5
        assert "No se pudo parsear" in resultado["problemas"][0]
    
    def test_detectar_tipo_pregunta_correcta(self):
        """Debe detectar pregunta que pide la correcta."""
        pregunta = {"enunciado": "¿Cuál es la capital de España?"}
        tipo = self.service._detectar_tipo_pregunta(pregunta)
        
        assert tipo == "CORRECTA"
    
    def test_detectar_tipo_pregunta_incorrecta(self):
        """Debe detectar pregunta que pide la incorrecta."""
        pregunta = {"enunciado": "Señale la opción INCORRECTA"}
        tipo = self.service._detectar_tipo_pregunta(pregunta)
        
        assert tipo == "INCORRECTA"
        
        pregunta2 = {"enunciado": "¿Cuál NO es un derecho fundamental?"}
        tipo2 = self.service._detectar_tipo_pregunta(pregunta2)
        
        assert tipo2 == "INCORRECTA"
    
    def test_construir_contexto_tai_organizacion(self):
        """Debe construir contexto para TAI organización."""
        contexto = self.service._construir_contexto(
            nombre_temario="Técnico Auxiliar de Informática",
            nombre_bloque="Organización del Estado"
        )
        
        assert "Derechos fundamentales" in contexto or "arts." in contexto
    
    def test_construir_contexto_aux_admin_ofimatica(self):
        """Debe construir contexto para Aux Admin ofimática."""
        contexto = self.service._construir_contexto(
            nombre_temario="Auxiliar Administrativo",
            nombre_bloque="Actividad administrativa y ofimática"
        )
        
        assert "Office" in contexto or "ofimática" in contexto.lower()