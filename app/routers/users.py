from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from app.models.tema import Temario
from app.schemas.usuario import UsuarioCreate, UsuarioLogin, UsuarioResponse
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/registro", status_code=status.HTTP_201_CREATED)
def registro(usuario_data: UsuarioCreate, db: Session = Depends(get_db)):
    """Registra un nuevo usuario."""
    
    # Verificar si el email ya existe
    existe = db.query(Usuario).filter(Usuario.email == usuario_data.email).first()
    if existe:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    # Verificar que el temario existe
    temario = db.query(Temario).filter(Temario.id == usuario_data.temario_id).first()
    if not temario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Temario no encontrado"
        )
    
    usuario = user_service.crear_usuario(db, usuario_data)
    
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "temario_id": usuario.temario_id,
        "temario_nombre": temario.nombre
    }


@router.post("/login")
def login(credentials: UsuarioLogin, db: Session = Depends(get_db)):
    """Inicia sesión."""
    
    usuario = user_service.autenticar_usuario(db, credentials.email, credentials.password)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    # Obtener nombre del temario
    temario_nombre = None
    if usuario.temario_id:
        temario = db.query(Temario).filter(Temario.id == usuario.temario_id).first()
        temario_nombre = temario.nombre if temario else None
    
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "temario_id": usuario.temario_id,
        "temario_nombre": temario_nombre
    }


@router.get("/{usuario_id}")
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Obtiene un usuario por ID."""
    
    usuario = user_service.obtener_usuario(db, usuario_id)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    temario_nombre = None
    if usuario.temario_id:
        temario = db.query(Temario).filter(Temario.id == usuario.temario_id).first()
        temario_nombre = temario.nombre if temario else None
    
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "temario_id": usuario.temario_id,
        "temario_nombre": temario_nombre
    }


@router.get("/{usuario_id}/estadisticas")
def obtener_estadisticas(usuario_id: int, db: Session = Depends(get_db)):
    """Obtiene estadísticas del usuario."""
    
    return user_service.obtener_estadisticas(db, usuario_id)