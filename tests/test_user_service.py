"""Tests para el servicio de usuarios."""

import pytest
from app.services.user_service import UserService, user_service
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate


class TestUserService:
    """Tests para UserService."""
    
    def setup_method(self):
        """Setup antes de cada test."""
        self.service = UserService()
    
    def test_crear_usuario(self, db):
        """Debe crear un usuario correctamente."""
        usuario_data = UsuarioCreate(
            email="nuevo@test.com",
            nombre="Nuevo Usuario",
            password="password123",
            temario_id=1
        )
        
        usuario = self.service.crear_usuario(db, usuario_data)
        
        assert usuario.id is not None
        assert usuario.email == "nuevo@test.com"
        assert usuario.nombre == "Nuevo Usuario"
        assert usuario.password_hash != "password123"  # Debe estar hasheado
    
    def test_crear_usuario_hashea_password(self, db):
        """El password debe guardarse hasheado."""
        usuario_data = UsuarioCreate(
            email="hash@test.com",
            nombre="Test Hash",
            password="mipassword",
            temario_id=1
        )
        
        usuario = self.service.crear_usuario(db, usuario_data)
        
        # El hash no debe ser igual al password original
        assert usuario.password_hash != "mipassword"
        # El hash debe tener formato bcrypt
        assert usuario.password_hash.startswith("$2b$")
    
    def test_autenticar_usuario_correcto(self, db):
        """Debe autenticar con credenciales correctas."""
        # Crear usuario primero
        usuario_data = UsuarioCreate(
            email="auth@test.com",
            nombre="Test Auth",
            password="password123",
            temario_id=1
        )
        self.service.crear_usuario(db, usuario_data)
        
        # Autenticar
        usuario = self.service.autenticar_usuario(db, "auth@test.com", "password123")
        
        assert usuario is not None
        assert usuario.email == "auth@test.com"
    
    def test_autenticar_usuario_password_incorrecto(self, db):
        """Debe rechazar password incorrecto."""
        # Crear usuario
        usuario_data = UsuarioCreate(
            email="auth2@test.com",
            nombre="Test Auth 2",
            password="password123",
            temario_id=1
        )
        self.service.crear_usuario(db, usuario_data)
        
        # Autenticar con password incorrecto
        usuario = self.service.autenticar_usuario(db, "auth2@test.com", "wrongpassword")
        
        assert usuario is None
    
    def test_autenticar_usuario_email_inexistente(self, db):
        """Debe rechazar email que no existe."""
        usuario = self.service.autenticar_usuario(db, "noexiste@test.com", "password")
        
        assert usuario is None
    
    def test_obtener_usuario(self, db, usuario):
        """Debe obtener usuario por ID."""
        resultado = self.service.obtener_usuario(db, usuario.id)
        
        assert resultado is not None
        assert resultado.id == usuario.id
        assert resultado.email == usuario.email
    
    def test_obtener_usuario_inexistente(self, db):
        """Debe devolver None si el usuario no existe."""
        resultado = self.service.obtener_usuario(db, 99999)
        
        assert resultado is None
    
    def test_obtener_estadisticas_sin_respuestas(self, db, usuario):
        """Estadísticas de usuario sin actividad."""
        stats = self.service.obtener_estadisticas(db, usuario.id)
        
        assert stats["total_tests"] == 0
        assert stats["total_respuestas"] == 0
        assert stats["respuestas_correctas"] == 0
        assert stats["porcentaje_acierto"] == 0
    
    def test_obtener_estadisticas_con_respuestas(self, db, usuario, tema, preguntas, temario):
        """Estadísticas de usuario con actividad."""
        from app.models.respuesta import Respuesta, SesionTest
        
        # Crear sesión completada
        sesion = SesionTest(
            usuario_id=usuario.id,
            tema_id=tema.id,
            config={},
            completado=True,
            puntuacion=80
        )
        db.add(sesion)
        db.commit()
        
        # Crear respuestas: 4 correctas, 1 incorrecta
        for i, pregunta in enumerate(preguntas):
            respuesta = Respuesta(
                usuario_id=usuario.id,
                sesion_id=sesion.id,
                pregunta_id=pregunta.id,
                opcion_elegida=0,
                correcta=(i < 4)  # Primeras 4 correctas
            )
            db.add(respuesta)
        db.commit()
        
        stats = self.service.obtener_estadisticas(db, usuario.id)
        
        assert stats["total_tests"] == 1
        assert stats["total_respuestas"] == 5
        assert stats["respuestas_correctas"] == 4
        assert stats["porcentaje_acierto"] == 80.0
        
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

    def test_registro_usuario_normal_requiere_temario(self, client):
        """Usuario normal sin temario se registra pero con temario_id=None."""
        response = client.post("/users/registro", json={
            "email": "normal@test.com",
            "nombre": "Normal",
            "password": "password123"
        })
        
        # Se permite el registro pero sin temario
        assert response.status_code == 201
        data = response.json()
        assert data["is_admin"] == False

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

    def test_login_usuario_normal(self, client, usuario):
        """Usuario normal devuelve is_admin=False."""
        response = client.post("/users/login", json={
            "email": "test@test.com",
            "password": "password123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_admin"] == False