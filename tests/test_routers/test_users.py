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
    
    def test_registro_admin_sin_temario(self, client):
        """Admin puede registrarse sin temario."""
        response = client.post("/users/registro", json={
            "email": "admin@admin.com",
            "nombre": "Admin",
            "password": "admin123"
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "admin@admin.com"
        assert data["is_admin"] == True
        assert data["temario_id"] is None
    
    def test_registro_usuario_normal_sin_temario(self, client):
        """Usuario normal puede registrarse sin temario."""
        response = client.post("/users/registro", json={
            "email": "normal@test.com",
            "nombre": "Normal",
            "password": "password123"
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["is_admin"] == False
    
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
    
    def test_login_admin(self, client, admin):
        """Admin puede hacer login y devuelve is_admin=True."""
        response = client.post("/users/login", json={
            "email": "admin@admin.com",
            "password": "admin123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_admin"] == True
        assert data["temario_id"] is None
    
    def test_login_usuario_normal_is_admin_false(self, client, usuario):
        """Usuario normal devuelve is_admin=False."""
        response = client.post("/users/login", json={
            "email": "test@test.com",
            "password": "password123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_admin"] == False
    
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

    # Tests CRUD Usuario adicionales

    def test_editar_usuario(self, client, usuario):
        """Debe editar el perfil del usuario."""
        response = client.put(
            f"/users/{usuario.id}",
            params={"nombre": "Nombre Editado"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Nombre Editado"

    def test_editar_usuario_temario(self, client, usuario, temario):
        """Debe cambiar el temario del usuario."""
        response = client.put(
            f"/users/{usuario.id}",
            params={"temario_id": temario.id}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["temario_id"] == temario.id

    def test_cambiar_password(self, client, usuario):
        """Debe cambiar la contraseña."""
        response = client.put(
            f"/users/{usuario.id}/password",
            params={"password_actual": "password123", "password_nuevo": "newpassword456"}
        )
        
        assert response.status_code == 200
        
        # Verificar que el nuevo password funciona
        response_login = client.post("/users/login", json={
            "email": "test@test.com",
            "password": "newpassword456"
        })
        assert response_login.status_code == 200

    def test_cambiar_password_incorrecto(self, client, usuario):
        """No debe cambiar contraseña si la actual es incorrecta."""
        response = client.put(
            f"/users/{usuario.id}/password",
            params={"password_actual": "wrongpassword", "password_nuevo": "newpassword"}
        )
        
        assert response.status_code == 400

    def test_eliminar_usuario(self, client, db):
        """Debe eliminar un usuario."""
        from app.models.usuario import Usuario
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        usuario = Usuario(
            email="eliminar@test.com",
            nombre="Para eliminar",
            password_hash=pwd_context.hash("password")
        )
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        
        response = client.delete(f"/users/{usuario.id}")
        
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Usuario eliminado"