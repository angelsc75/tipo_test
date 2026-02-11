"""Tests para el servicio de generación de preguntas."""

import pytest
from unittest.mock import Mock, patch
from app.services.llm.generador_service import GeneradorService


class TestGeneradorService:
    """Tests para GeneradorService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = GeneradorService()
    
    @patch.object(GeneradorService, '__init__', lambda x: None)
    def test_generar_preguntas_respuesta_valida(self):
        """Debe parsear correctamente la respuesta de OpenAI."""
        service = GeneradorService()
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        [
            {
                "enunciado": "¿Cuál es la capital de España?",
                "opciones": [
                    {"texto": "Madrid", "correcta": true},
                    {"texto": "Barcelona", "correcta": false},
                    {"texto": "Valencia", "correcta": false},
                    {"texto": "Sevilla", "correcta": false}
                ],
                "explicacion": "Madrid es la capital",
                "concepto_clave": "geografía"
            }
        ]
        '''
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        resultado = service.generar(
            titulo_tema="Geografía de España",
            conceptos=["capital", "ciudades"],
            num_preguntas=1
        )
        
        assert len(resultado) == 1
        assert resultado[0]["enunciado"] == "¿Cuál es la capital de España?"
        assert len(resultado[0]["opciones"]) == 4
    
    @patch.object(GeneradorService, '__init__', lambda x: None)
    def test_generar_preguntas_limpia_markdown(self):
        """Debe limpiar respuesta con formato markdown."""
        service = GeneradorService()
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''```json
        [
            {
                "enunciado": "Pregunta test",
                "opciones": [
                    {"texto": "A", "correcta": true},
                    {"texto": "B", "correcta": false},
                    {"texto": "C", "correcta": false},
                    {"texto": "D", "correcta": false}
                ],
                "explicacion": "Explicación",
                "concepto_clave": "test"
            }
        ]
```'''
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        resultado = service.generar("Tema", ["concepto"], num_preguntas=1)
        
        assert len(resultado) == 1
        assert resultado[0]["enunciado"] == "Pregunta test"
    
    @patch.object(GeneradorService, '__init__', lambda x: None)
    def test_generar_preguntas_error_json(self):
        """Debe lanzar error si la respuesta no es JSON válido."""
        service = GeneradorService()
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "No es JSON"
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        service.openai_client = mock_client
        
        with pytest.raises(ValueError, match="JSON válido"):
            service.generar("Tema", ["concepto"])
    
    def test_construir_contexto_ofimatica(self):
        """Debe construir contexto específico para ofimática."""
        contexto = self.service._construir_contexto(
            nombre_temario="Auxiliar Administrativo del Estado",
            nombre_bloque="Actividad administrativa y ofimática"
        )
        
        assert "Office" in contexto or "ofimática" in contexto.lower()
    
    def test_construir_contexto_sistemas_comunicaciones(self):
        """Debe construir contexto para sistemas y comunicaciones."""
        contexto = self.service._construir_contexto(
            nombre_temario="Técnico Auxiliar de Informática",
            nombre_bloque="Sistemas y comunicaciones"
        )
        
        assert "TCP/IP" in contexto or "redes" in contexto.lower()
    
    def test_construir_ejemplos_sin_ejemplos(self):
        """Debe devolver vacío si no hay ejemplos."""
        resultado = self.service._construir_ejemplos(None)
        assert resultado == ""
        
        resultado = self.service._construir_ejemplos([])
        assert resultado == ""
    
    def test_construir_ejemplos_con_ejemplos(self):
        """Debe construir texto con ejemplos."""
        ejemplos = [
            {
                "enunciado": "¿Pregunta ejemplo?",
                "opciones": [
                    {"texto": "Opción A", "correcta": True},
                    {"texto": "Opción B", "correcta": False}
                ]
            }
        ]
        
        resultado = self.service._construir_ejemplos(ejemplos)
        
        assert "EJEMPLO" in resultado
        assert "¿Pregunta ejemplo?" in resultado
        assert "CORRECTA" in resultado