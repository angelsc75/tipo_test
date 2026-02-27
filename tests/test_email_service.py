"""Tests para el servicio de email."""

import pytest
from unittest.mock import patch, MagicMock


class TestEmailService:
    """Tests para EmailService."""
    
    @patch('app.services.email_service.settings')
    @patch('app.services.email_service.resend')
    def test_notificar_reporte_exitoso(self, mock_resend, mock_settings):
        """Debe enviar email cuando está configurado."""
        # Configurar mocks
        mock_settings.resend_api_key = "test_key"
        mock_settings.admin_email = "admin@test.com"
        
        # Importar después de mockear
        from app.services.email_service import EmailService
        service = EmailService()
        service.admin_email = "admin@test.com"
        
        # Ejecutar
        service.notificar_reporte(
            reporte_id=1,
            pregunta_id=10,
            enunciado="¿Cuál es la capital de España?",
            usuario_nombre="Test User",
            usuario_email="user@test.com",
            comentario="La respuesta correcta está mal"
        )
        
        # Verificar que se llamó a resend
        mock_resend.Emails.send.assert_called_once()
        
        # Verificar contenido del email
        call_args = mock_resend.Emails.send.call_args[0][0]
        assert call_args["to"] == "admin@test.com"
        assert "Pregunta #10" in call_args["subject"]
        assert "¿Cuál es la capital de España?" in call_args["html"]
        assert "Test User" in call_args["html"]
    
    @patch('app.services.email_service.settings')
    @patch('app.services.email_service.resend')
    def test_notificar_reporte_sin_configurar(self, mock_resend, mock_settings):
        """No debe enviar email si no está configurado."""
        mock_settings.resend_api_key = ""
        mock_settings.admin_email = ""
        
        from app.services.email_service import EmailService
        service = EmailService()
        service.admin_email = ""
        
        service.notificar_reporte(
            reporte_id=1,
            pregunta_id=10,
            enunciado="Test",
            usuario_nombre="User",
            usuario_email="user@test.com"
        )
        
        # No debe llamar a resend
        mock_resend.Emails.send.assert_not_called()
    
    @patch('app.services.email_service.settings')
    @patch('app.services.email_service.resend')
    def test_notificar_reporte_sin_comentario(self, mock_resend, mock_settings):
        """Debe funcionar sin comentario."""
        mock_settings.resend_api_key = "test_key"
        mock_settings.admin_email = "admin@test.com"
        
        from app.services.email_service import EmailService
        service = EmailService()
        service.admin_email = "admin@test.com"
        
        service.notificar_reporte(
            reporte_id=1,
            pregunta_id=10,
            enunciado="Pregunta test",
            usuario_nombre="User",
            usuario_email="user@test.com",
            comentario=None
        )
        
        mock_resend.Emails.send.assert_called_once()
        call_args = mock_resend.Emails.send.call_args[0][0]
        assert "Sin comentario" in call_args["html"]
    
    @patch('app.services.email_service.settings')
    @patch('app.services.email_service.resend')
    def test_notificar_reporte_error_envio(self, mock_resend, mock_settings):
        """Debe manejar errores de envío sin fallar."""
        mock_settings.resend_api_key = "test_key"
        mock_settings.admin_email = "admin@test.com"
        mock_resend.Emails.send.side_effect = Exception("Error de red")
        
        from app.services.email_service import EmailService
        service = EmailService()
        service.admin_email = "admin@test.com"
        
        # No debe lanzar excepción
        service.notificar_reporte(
            reporte_id=1,
            pregunta_id=10,
            enunciado="Test",
            usuario_nombre="User",
            usuario_email="user@test.com"
        )