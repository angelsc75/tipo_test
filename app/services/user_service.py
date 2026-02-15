from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.models.usuario import Usuario
from app.models.tema import Temario
from app.schemas.usuario import UsuarioCreate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    def __init__(self):
        pass

    def crear_usuario(self, db: Session, usuario_data: UsuarioCreate) -> Usuario:
        """Crea un nuevo usuario."""
        
        password_hash = pwd_context.hash(usuario_data.password)
        
        # Determinar si es admin por el email
        is_admin = usuario_data.email == "admin@admin.com"
        
        usuario = Usuario(
            email=usuario_data.email,
            nombre=usuario_data.nombre,
            password_hash=password_hash,
            temario_id=usuario_data.temario_id,
            is_admin=is_admin
        )
        
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        
        return usuario

    def autenticar_usuario(self, db: Session, email: str, password: str) -> Usuario:
        """Autentica un usuario por email y contraseña."""
        
        usuario = db.query(Usuario).filter(Usuario.email == email).first()
        
        if not usuario:
            return None
        
        if not pwd_context.verify(password, usuario.password_hash):
            return None
        
        return usuario

    def obtener_usuario(self, db: Session, usuario_id: int) -> Usuario:
        """Obtiene un usuario por ID."""
        return db.query(Usuario).filter(Usuario.id == usuario_id).first()

    def obtener_estadisticas(self, db: Session, usuario_id: int) -> dict:
        """Obtiene estadísticas básicas de un usuario."""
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
        
        porcentaje = 0
        if total_respuestas > 0:
            porcentaje = (respuestas_correctas / total_respuestas) * 100
        
        return {
            "total_tests": total_tests,
            "total_respuestas": total_respuestas,
            "respuestas_correctas": respuestas_correctas,
            "porcentaje_acierto": round(porcentaje, 1)
        }

    def verificar_password(self, password: str, password_hash: str) -> bool:
        """Verifica si el password coincide con el hash."""
        return pwd_context.verify(password, password_hash)

    def hashear_password(self, password: str) -> str:
        """Genera el hash de un password."""
        return pwd_context.hash(password)
user_service = UserService()
