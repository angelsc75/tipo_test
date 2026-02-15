from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from app.models.tema import Temario
from app.schemas.usuario import UsuarioCreate, UsuarioLogin, UsuarioResponse
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/registro", status_code=status.HTTP_201_CREATED)
def registrar_usuario(
    usuario_data: UsuarioCreate,
    db: Session = Depends(get_db)
):
    """Registra un nuevo usuario."""
    
    # Verificar si el email ya existe
    usuario_existente = db.query(Usuario).filter(
        Usuario.email == usuario_data.email
    ).first()
    
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    # Verificar temario solo si no es admin
    if usuario_data.temario_id:
        temario = db.query(Temario).filter(Temario.id == usuario_data.temario_id).first()
        if not temario:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Temario no encontrado"
            )
    
    usuario = user_service.crear_usuario(db, usuario_data)
    
    # Obtener nombre del temario si existe
    temario_nombre = None
    if usuario.temario_id:
        temario = db.query(Temario).filter(Temario.id == usuario.temario_id).first()
        temario_nombre = temario.nombre if temario else None
    
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "temario_id": usuario.temario_id,
        "temario_nombre": temario_nombre,
        "is_admin": usuario.is_admin,
        "created_at": usuario.created_at
    }


@router.post("/login")
def login(
    credentials: UsuarioLogin,
    db: Session = Depends(get_db)
):
    """Autentica un usuario."""
    
    usuario = user_service.autenticar_usuario(db, credentials.email, credentials.password)
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )
    
    # Obtener nombre del temario si existe
    temario_nombre = None
    if usuario.temario_id:
        temario = db.query(Temario).filter(Temario.id == usuario.temario_id).first()
        temario_nombre = temario.nombre if temario else None
    
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "temario_id": usuario.temario_id,
        "temario_nombre": temario_nombre,
        "is_admin": usuario.is_admin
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
# CRUD Usuarios (complemento a los existentes)

@router.put("/{usuario_id}")
def editar_usuario(
    usuario_id: int,
    nombre: str = None,
    email: str = None,
    temario_id: int = None,
    db: Session = Depends(get_db)
):
    """Edita el perfil de un usuario."""
    from app.models.tema import Temario
    
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if nombre is not None:
        usuario.nombre = nombre
    
    if email is not None:
        # Verificar que el email no esté en uso por otro usuario
        email_existente = db.query(Usuario).filter(
            Usuario.email == email,
            Usuario.id != usuario_id
        ).first()
        
        if email_existente:
            raise HTTPException(status_code=400, detail="El email ya está en uso")
        
        usuario.email = email
    
    if temario_id is not None:
        # Verificar que el temario existe
        temario = db.query(Temario).filter(Temario.id == temario_id).first()
        if not temario:
            raise HTTPException(status_code=400, detail="Temario no encontrado")
        
        usuario.temario_id = temario_id
    
    db.commit()
    db.refresh(usuario)
    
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
        "temario_nombre": temario_nombre,
        "mensaje": "Usuario actualizado"
    }


@router.put("/{usuario_id}/password")
def cambiar_password(
    usuario_id: int,
    password_actual: str,
    password_nuevo: str,
    db: Session = Depends(get_db)
):
    """Cambia la contraseña de un usuario."""
    
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Verificar password actual
    if not user_service.verificar_password(password_actual, usuario.password_hash):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
    
    # Actualizar password
    usuario.password_hash = user_service.hashear_password(password_nuevo)
    db.commit()
    
    return {"mensaje": "Contraseña actualizada"}


@router.delete("/{usuario_id}")
def eliminar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db)
):
    """Elimina un usuario y sus datos asociados."""
    from app.models.respuesta import Respuesta, SesionTest
    
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Eliminar respuestas
    db.query(Respuesta).filter(Respuesta.usuario_id == usuario_id).delete()
    
    # Eliminar sesiones de test
    db.query(SesionTest).filter(SesionTest.usuario_id == usuario_id).delete()
    
    # Eliminar usuario
    db.delete(usuario)
    db.commit()
    
    return {"mensaje": "Usuario eliminado", "usuario_id": usuario_id}