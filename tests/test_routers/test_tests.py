"""Tests para el router de tests."""

import pytest
from unittest.mock import patch


class TestTestsRouter:
    """Tests para /tests endpoints."""
    
    def test_listar_temarios(self, client, temario):
        """Debe listar los temarios disponibles."""
        response = client.get("/tests/temarios")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["nombre"] == temario.nombre
    
    def test_listar_bloques_temario(self, client, temario, bloque):
        """Debe listar bloques de un temario."""
        response = client.get(f"/tests/temarios/{temario.id}/bloques")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["nombre"] == bloque.nombre
    
    def test_listar_temas_bloque(self, client, bloque, tema):
        """Debe listar temas de un bloque."""
        response = client.get(f"/tests/bloques/{bloque.id}/temas")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["titulo"] == tema.titulo
    
    def test_obtener_config_examen(self, client, temario):
        """Debe obtener la configuración de examen."""
        response = client.get(f"/tests/temarios/{temario.id}/config-examen")
        
        assert response.status_code == 200
        data = response.json()
        assert data["temario_id"] == temario.id
        assert "config_examen" in data
    
    def test_iniciar_test_tema(self, client, usuario, tema, preguntas):
        """Debe iniciar un test de tema."""
        response = client.post(
            f"/tests/iniciar?usuario_id={usuario.id}",
            json={
                "tema_id": tema.id,
                "config": {"num_preguntas": 3, "num_opciones": 4}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "sesion_id" in data
        assert "preguntas" in data
        assert len(data["preguntas"]) == 3
    
    def test_iniciar_test_bloque(self, client, usuario, bloque, tema, preguntas):
        """Debe iniciar un test de bloque."""
        response = client.post(
            f"/tests/iniciar?usuario_id={usuario.id}",
            json={
                "bloque_id": bloque.id,
                "config": {"num_preguntas": 3, "num_opciones": 4}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "sesion_id" in data
        assert len(data["preguntas"]) == 3
    
    def test_iniciar_test_sin_preguntas(self, client, usuario, tema):
        """Debe devolver error si no hay preguntas."""
        response = client.post(
            f"/tests/iniciar?usuario_id={usuario.id}",
            json={
                "tema_id": tema.id,
                "config": {"num_preguntas": 5, "num_opciones": 4}
            }
        )
        
        assert response.status_code == 404
        assert "No hay preguntas" in response.json()["detail"]
    
    def test_responder_pregunta(self, client, usuario, sesion_test, preguntas):
        """Debe registrar una respuesta."""
        response = client.post(
            "/tests/responder",
            params={
                "sesion_id": sesion_test.id,
                "usuario_id": usuario.id
            },
            json={
                "pregunta_id": preguntas[0].id,
                "opcion_elegida": 0,
                "tiempo_respuesta": 5.0
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "correcta" in data
    
    def test_finalizar_test(self, client, usuario, sesion_test, preguntas):
        """Debe finalizar un test y calcular puntuación."""
        # Primero responder algunas preguntas
        for i, pregunta in enumerate(preguntas[:3]):
            client.post(
                "/tests/responder",
                params={
                    "sesion_id": sesion_test.id,
                    "usuario_id": usuario.id
                },
                json={
                    "pregunta_id": pregunta.id,
                    "opcion_elegida": 0,
                    "tiempo_respuesta": 1.0
                }
            )
        
        # Finalizar
        response = client.post(f"/tests/finalizar?sesion_id={sesion_test.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert "puntuacion" in data
        assert "correctas" in data
        assert "total_preguntas" in data
    
    def test_obtener_historial(self, client, usuario):
        """Debe obtener el historial de tests."""
        response = client.get(f"/tests/historial/{usuario.id}?limite=10")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_obtener_estadisticas_por_tema(self, client, usuario):
        """Debe obtener estadísticas por tema."""
        response = client.get(f"/tests/estadisticas/{usuario.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    def test_reportar_pregunta(self, client, usuario, preguntas):
        """Debe crear un reporte de pregunta."""
        with patch('app.routers.tests.email_service') as mock_email:
            response = client.post(
                "/tests/reportar",
                params={
                    "pregunta_id": preguntas[0].id,
                    "usuario_id": usuario.id,
                    "comentario": "La respuesta correcta está mal"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["mensaje"] == "Reporte enviado"
            assert "reporte_id" in data
            
            # Verificar que se llamó al servicio de email
            mock_email.notificar_reporte.assert_called_once()

    def test_reportar_pregunta_sin_comentario(self, client, usuario, preguntas):
        """Debe crear reporte sin comentario."""
        with patch('app.routers.tests.email_service') as mock_email:
            response = client.post(
                "/tests/reportar",
                params={
                    "pregunta_id": preguntas[0].id,
                    "usuario_id": usuario.id
                }
            )
            
            assert response.status_code == 200
            assert "reporte_id" in response.json()

    def test_reportar_pregunta_inexistente(self, client, usuario):
        """Debe devolver error si la pregunta no existe."""
        response = client.post(
            "/tests/reportar",
            params={
                "pregunta_id": 99999,
                "usuario_id": usuario.id,
                "comentario": "Test"
            }
        )
        
        assert response.status_code == 404
        assert "no encontrada" in response.json()["detail"]