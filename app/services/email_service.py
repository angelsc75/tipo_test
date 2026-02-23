"""Servicio para envío de emails."""

import resend
from app.config import settings


class EmailService:
    """Servicio para enviar notificaciones por email."""
    
    def __init__(self):
        resend.api_key = settings.resend_api_key
        self.admin_email = settings.admin_email
    
    def notificar_reporte(
        self, 
        reporte_id: int, 
        pregunta_id: int, 
        enunciado: str,
        usuario_nombre: str,
        usuario_email: str,
        comentario: str = None
    ):
        """Envía notificación de nuevo reporte al admin."""
        
        if not settings.resend_api_key or not self.admin_email:
            print("Email no configurado, saltando notificación")
            return
        
        asunto = f"🚩 Nuevo reporte - Pregunta #{pregunta_id}"
        
        contenido = f"""
        <h2>Nuevo reporte de pregunta</h2>
        
        <h3>Datos del reporte</h3>
        <p><strong>ID Reporte:</strong> {reporte_id}</p>
        <p><strong>Comentario del usuario:</strong> {comentario or 'Sin comentario'}</p>
        
        <h3>Pregunta reportada</h3>
        <p><strong>ID Pregunta:</strong> {pregunta_id}</p>
        <p><strong>Enunciado:</strong> {enunciado}</p>
        
        <h3>Usuario que reporta</h3>
        <p><strong>Nombre:</strong> {usuario_nombre}</p>
        <p><strong>Email:</strong> {usuario_email}</p>
        
        <br>
        <p>Revisa el reporte en el <a href="https://tipotestangelsc75.streamlit.app">panel de administración</a>.</p>
        """
        
        try:
            resend.Emails.send({
                "from": "Tipo Test <onboarding@resend.dev>",
                "to": self.admin_email,
                "subject": asunto,
                "html": contenido
            })
            print(f"Email enviado: Reporte #{reporte_id}")
        except Exception as e:
            print(f"Error enviando email: {e}")


email_service = EmailService()