"""Tests para el router de usuarios."""

import pytest


class TestUsersRouter:
    """Tests para /users endpoints."""
    
    def test_registro_exitoso(self, client, temario):
        """Debe registrar un usuario correctamente."""
        response = client.post("/users/registro", json={
            "email": "nuevo@test.com",
            "nombre": "Nuevo Usuario",
            "password": "password123",
            "temario_id": temario.id
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "nuevo@test.com"
        assert data["nombre"] == "Nuevo Usuario"
        assert data["temario_id"] == temario.id
    
    def test_registro_email_duplicado(self, client, temario, usuario):
        """Debe rechazar email duplicado."""
        response = client.post("/users/registro", json={
            "email": "test@test.com",  # Ya existe
            "nombre": "Otro Usuario",
            "password": "password123",
            "temario_id": temario.id
        })
        
        assert response.status_code == 400
        assert "ya está registrado" in response.json()["detail"]
    
    def test_registro_temario_inexistente(self, client):
        """Debe rechazar temario que no existe."""
        response = client.post("/users/registro", json={
            "email": "nuevo@test.com",
            "nombre": "Nuevo",
            "password": "password123",
            "temario_id": 99999
        })
        
        assert response.status_code == 400
        assert "Temario" in response.json()["detail"]
    
    def test_registro_datos_invalidos(self, client, temario):
        """Debe rechazar datos inválidos."""
        response = client.post("/users/registro", json={
            "email": "no-es-email",
            "nombre": "Test",
            "password": "123",
            "temario_id": temario.id
        })
        
        assert response.status_code == 422
    
    def test_login_exitoso(self, client, usuario):
        """Debe autenticar correctamente."""
        response = client.post("/users/login", json={
            "email": "test@test.com",
            "password": "password123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@test.com"
        assert "id" in data
    
    def test_login_password_incorrecto(self, client, usuario):
        """Debe rechazar password incorrecto."""
        response = client.post("/users/login", json={
            "email": "test@test.com",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401
    
    def test_login_email_inexistente(self, client):
        """Debe rechazar email que no existe."""
        response = client.post("/users/login", json={
            "email": "noexiste@test.com",
            "password": "password123"
        })
        
        assert response.status_code == 401
    
    def test_obtener_usuario(self, client, usuario):
        """Debe obtener usuario por ID."""
        response = client.get(f"/users/{usuario.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == usuario.id
        assert data["email"] == usuario.email
    
    def test_obtener_usuario_inexistente(self, client):
        """Debe devolver 404 para usuario inexistente."""
        response = client.get("/users/99999")
        
        assert response.status_code == 404
    
    def test_obtener_estadisticas(self, client, usuario):
        """Debe obtener estadísticas del usuario."""
        response = client.get(f"/users/{usuario.id}/estadisticas")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_tests" in data
        assert "total_respuestas" in data
        assert "porcentaje_acierto" in data