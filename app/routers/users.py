from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.usuario import UsuarioCreate, UsuarioResponse, UsuarioLogin
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["usuarios"])


@router.post("/registro", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario_data: UsuarioCreate, db: Session = Depends(get_db)):
    """Registra un nuevo usuario."""
    
    try:
        usuario = user_service.crear_usuario(db, usuario_data)
        return usuario
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=UsuarioResponse)
def login(login_data: UsuarioLogin, db: Session = Depends(get_db)):
    """Autentica un usuario."""
    
    usuario = user_service.autenticar(db, login_data.email, login_data.password)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    return usuario


@router.get("/{usuario_id}", response_model=UsuarioResponse)
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Obtiene un usuario por ID."""
    
    usuario = user_service.get_by_id(db, usuario_id)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    return usuario


@router.get("/{usuario_id}/estadisticas")
def obtener_estadisticas(usuario_id: int, db: Session = Depends(get_db)):
    """Obtiene las estadísticas de un usuario."""
    
    usuario = user_service.get_by_id(db, usuario_id)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    return user_service.obtener_estadisticas(db, usuario_id)