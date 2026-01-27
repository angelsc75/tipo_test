from sqlalchemy.orm import Session
from passlib.context import CryptContext
from typing import Optional

from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    def __init__(self):
        pass

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, password: str, password_hash: str) -> bool:
        return pwd_context.verify(password, password_hash)

    def get_by_email(self, db: Session, email: str) -> Optional[Usuario]:
        return db.query(Usuario).filter(Usuario.email == email).first()

    def get_by_id(self, db: Session, usuario_id: int) -> Optional[Usuario]:
        return db.query(Usuario).filter(Usuario.id == usuario_id).first()

    def crear_usuario(self, db: Session, usuario_data: UsuarioCreate) -> Usuario:
        # Verificar si ya existe
        if self.get_by_email(db, usuario_data.email):
            raise ValueError("El email ya está registrado")

        usuario = Usuario(
            email=usuario_data.email,
            nombre=usuario_data.nombre,
            password_hash=self.hash_password(usuario_data.password)
        )

        db.add(usuario)
        db.commit()
        db.refresh(usuario)

        return usuario

    def autenticar(self, db: Session, email: str, password: str) -> Optional[Usuario]:
        usuario = self.get_by_email(db, email)
        
        if not usuario:
            return None
        
        if not self.verify_password(password, usuario.password_hash):
            return None

        return usuario

    def obtener_estadisticas(self, db: Session, usuario_id: int) -> dict:
        from app.models.respuesta import Respuesta, SesionTest

        total_tests = db.query(SesionTest).filter(
            SesionTest.usuario_id == usuario_id,
            SesionTest.completado == True
        ).count()

        total_respuestas = db.query(Respuesta).filter(
            Respuesta.usuario_id == usuario_id
        ).count()

        respuestas_correctas = db.query(Respuesta).filter(
            Respuesta.usuario_id == usuario_id,
            Respuesta.correcta == True
        ).count()

        porcentaje_acierto = 0
        if total_respuestas > 0:
            porcentaje_acierto = (respuestas_correctas / total_respuestas) * 100

        return {
            "total_tests": total_tests,
            "total_respuestas": total_respuestas,
            "respuestas_correctas": respuestas_correctas,
            "porcentaje_acierto": round(porcentaje_acierto, 1)
        }


# Instancia global
user_service = UserService()
