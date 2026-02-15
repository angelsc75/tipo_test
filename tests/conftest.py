"""Configuración y fixtures para tests."""

import os
os.environ["TESTING"] = "true"

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import JSON as GenericJSON
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta
from app.models.usuario import Usuario
from app.models.respuesta import Respuesta, SesionTest


# Base de datos de test (SQLite)
TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    TEST_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# Reemplazar JSONB por JSON para SQLite
for table in Base.metadata.tables.values():
    for column in table.columns:
        if isinstance(column.type, JSONB):
            column.type = GenericJSON()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override de la dependencia de DB para tests."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override global para todos los tests
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db():
    """Crea una base de datos limpia para cada test."""
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Cliente de pruebas con DB de test."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def temario(db):
    """Crea un temario de prueba."""
    temario = Temario(
        nombre="Temario Test",
        descripcion="Temario para tests",
        config_examen={
            "total_preguntas": 10,
            "distribucion": [
                {"bloque_num": 1, "preguntas": 5},
                {"bloque_num": 2, "preguntas": 5}
            ]
        }
    )
    db.add(temario)
    db.commit()
    db.refresh(temario)
    return temario


@pytest.fixture
def bloque(db, temario):
    """Crea un bloque de prueba."""
    bloque = Bloque(
        temario_id=temario.id,
        numero=1,
        nombre="Bloque Test",
        orden=1
    )
    db.add(bloque)
    db.commit()
    db.refresh(bloque)
    return bloque


@pytest.fixture
def bloque2(db, temario):
    """Crea un segundo bloque de prueba."""
    bloque = Bloque(
        temario_id=temario.id,
        numero=2,
        nombre="Bloque Test 2",
        orden=2
    )
    db.add(bloque)
    db.commit()
    db.refresh(bloque)
    return bloque


@pytest.fixture
def tema(db, bloque):
    """Crea un tema de prueba."""
    tema = Tema(
        bloque_id=bloque.id,
        numero=1,
        titulo="Tema de prueba para tests",
        conceptos_clave=["concepto1", "concepto2"],
        orden=1
    )
    db.add(tema)
    db.commit()
    db.refresh(tema)
    return tema


@pytest.fixture
def tema2(db, bloque2):
    """Crea un tema en el segundo bloque."""
    tema = Tema(
        bloque_id=bloque2.id,
        numero=1,
        titulo="Tema de prueba bloque 2",
        conceptos_clave=["concepto3", "concepto4"],
        orden=1
    )
    db.add(tema)
    db.commit()
    db.refresh(tema)
    return tema


@pytest.fixture
def usuario(db):
    """Crea un usuario de prueba."""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    usuario = Usuario(
        email="test@test.com",
        nombre="Usuario Test",
        password_hash=pwd_context.hash("password123")
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@pytest.fixture
def usuario_con_temario(db, temario):
    """Crea un usuario con temario asignado."""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    usuario = Usuario(
        email="contemario@test.com",
        nombre="Usuario Con Temario",
        password_hash=pwd_context.hash("password123"),
        temario_id=temario.id
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario

@pytest.fixture
def admin(db):
    """Crea un usuario admin de prueba."""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    admin = Usuario(
        email="admin@admin.com",
        nombre="Admin Test",
        password_hash=pwd_context.hash("admin123"),
        temario_id=None,
        is_admin=True
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin

@pytest.fixture
def preguntas(db, tema, temario):
    """Crea varias preguntas de prueba."""
    preguntas_lista = []
    for i in range(5):
        pregunta = Pregunta(
            tema_id=tema.id,
            temario_id=temario.id,
            contenido={
                "enunciado": f"Pregunta de prueba {i+1}",
                "opciones": [
                    {"texto": "Opción A", "correcta": i == 0},
                    {"texto": "Opción B", "correcta": i == 1},
                    {"texto": "Opción C", "correcta": i == 2},
                    {"texto": "Opción D", "correcta": i == 3 or i == 4}
                ],
                "explicacion": "Explicación de prueba"
            },
            estado="aprobada",
            activa=True
        )
        db.add(pregunta)
        preguntas_lista.append(pregunta)
    
    db.commit()
    for p in preguntas_lista:
        db.refresh(p)
    
    return preguntas_lista


@pytest.fixture
def preguntas_bloque2(db, tema2, temario):
    """Crea preguntas para el segundo bloque."""
    preguntas_lista = []
    for i in range(5):
        pregunta = Pregunta(
            tema_id=tema2.id,
            temario_id=temario.id,
            contenido={
                "enunciado": f"Pregunta bloque 2 - {i+1}",
                "opciones": [
                    {"texto": "Opción A", "correcta": True},
                    {"texto": "Opción B", "correcta": False},
                    {"texto": "Opción C", "correcta": False},
                    {"texto": "Opción D", "correcta": False}
                ],
                "explicacion": "Explicación"
            },
            estado="aprobada",
            activa=True
        )
        db.add(pregunta)
        preguntas_lista.append(pregunta)
    
    db.commit()
    for p in preguntas_lista:
        db.refresh(p)
    
    return preguntas_lista


@pytest.fixture
def sesion_test(db, usuario, tema):
    """Crea una sesión de test."""
    sesion = SesionTest(
        usuario_id=usuario.id,
        tema_id=tema.id,
        config={"num_preguntas": 5},
        completado=False
    )
    db.add(sesion)
    db.commit()
    db.refresh(sesion)
    return sesion
