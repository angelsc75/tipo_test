from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db
from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta
from app.schemas.respuesta import SesionTestCreate, SesionTestResponse, RespuestaCreate, ResultadoTest
from app.schemas.pregunta import PreguntaResponse
from app.services.test_service import test_service
from app.services.llm_service import llm_service
from app.models.pregunta import Reporte

router = APIRouter(prefix="/tests", tags=["tests"])

# Añade estos endpoints en app/routers/tests.py (al principio, después de los imports)

@router.get("/temarios")
def listar_temarios(db: Session = Depends(get_db)):
    """Lista todos los temarios disponibles."""
    
    temarios = db.query(Temario).all()
    
    return [
        {
            "id": t.id,
            "nombre": t.nombre,
            "descripcion": t.descripcion
        }
        for t in temarios
    ]


@router.get("/temarios/{temario_id}/bloques")
def listar_bloques_temario(temario_id: int, db: Session = Depends(get_db)):
    """Lista los bloques de un temario."""
    
    bloques = db.query(Bloque).filter(
        Bloque.temario_id == temario_id
    ).order_by(Bloque.orden).all()
    
    return [
        {
            "id": b.id,
            "numero": b.numero,
            "nombre": b.nombre
        }
        for b in bloques
    ]
@router.get("/bloques")
def listar_bloques(db: Session = Depends(get_db)):
    """Lista todos los bloques disponibles."""
    
    bloques = db.query(Bloque).order_by(Bloque.orden).all()
    
    return [
        {
            "id": b.id,
            "numero": b.numero,
            "nombre": b.nombre,
            "descripcion": b.descripcion
        }
        for b in bloques
    ]


@router.get("/bloques/{bloque_id}/temas")
def listar_temas(bloque_id: int, db: Session = Depends(get_db)):
    """Lista los temas de un bloque."""
    
    bloque = db.query(Bloque).filter(Bloque.id == bloque_id).first()
    
    if not bloque:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bloque no encontrado"
        )
    
    temas = db.query(Tema).filter(Tema.bloque_id == bloque_id).order_by(Tema.orden).all()
    
    return [
        {
            "id": t.id,
            "numero": t.numero,
            "titulo": t.titulo,
            "conceptos_clave": t.conceptos_clave
        }
        for t in temas
    ]


@router.post("/iniciar", response_model=dict)
def iniciar_test(
    sesion_data: SesionTestCreate,
    usuario_id: int,
    db: Session = Depends(get_db)
):
    """Inicia una nueva sesión de test y devuelve las preguntas."""
    
    # Validar que se especifica tema o bloque
    if not sesion_data.tema_id and not sesion_data.bloque_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debes especificar tema_id o bloque_id"
        )
    
    # Obtener preguntas pasando usuario_id para evitar repeticiones
    if sesion_data.tema_id:
        preguntas = test_service.obtener_preguntas_tema(
            db,
            sesion_data.tema_id,
            sesion_data.config.num_preguntas,
            usuario_id=usuario_id
        )
    else:
        preguntas = test_service.obtener_preguntas_bloque(
            db,
            sesion_data.bloque_id,
            sesion_data.config.num_preguntas,
            usuario_id=usuario_id
        )
    
    if not preguntas:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay preguntas disponibles"
        )
    
    # Crear sesión
    sesion = test_service.crear_sesion(db, usuario_id, sesion_data)
    
    # Preparar preguntas para enviar (sin marcar correctas)
    preguntas_response = []
    for p in preguntas:
        opciones_sin_respuesta = [
            {"texto": op["texto"]}
            for op in p.contenido.get("opciones", [])
        ]
        
        preguntas_response.append({
            "id": p.id,
            "enunciado": p.contenido.get("enunciado"),
            "opciones": opciones_sin_respuesta
        })
    
    return {
        "sesion_id": sesion.id,
        "preguntas": preguntas_response
    }


@router.post("/responder")
def registrar_respuesta(
    sesion_id: int,
    usuario_id: int,
    respuesta_data: RespuestaCreate,
    db: Session = Depends(get_db)
):
    """Registra la respuesta a una pregunta."""
    
    respuesta = test_service.registrar_respuesta(
        db,
        usuario_id=usuario_id,
        sesion_id=sesion_id,
        pregunta_id=respuesta_data.pregunta_id,
        opcion_elegida=respuesta_data.opcion_elegida,
        tiempo_respuesta=respuesta_data.tiempo_respuesta
    )
    
    # Obtener la pregunta para devolver si es correcta
    pregunta = db.query(Pregunta).filter(Pregunta.id == respuesta_data.pregunta_id).first()
    
    return {
        "correcta": respuesta.correcta,
        "explicacion": pregunta.contenido.get("explicacion") if pregunta else None
    }


@router.post("/finalizar", response_model=ResultadoTest)
def finalizar_test(
    sesion_id: int,
    db: Session = Depends(get_db)
):
    """Finaliza un test y devuelve los resultados."""
    
    try:
        resultado = test_service.finalizar_sesion(db, sesion_id)
        return resultado
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/historial/{usuario_id}")
def obtener_historial(
    usuario_id: int,
    limite: int = 10,
    db: Session = Depends(get_db)
):
    """Obtiene el historial de tests de un usuario."""
    
    return test_service.obtener_historial(db, usuario_id, limite)


@router.get("/estadisticas/{usuario_id}")
def estadisticas_por_tema(
    usuario_id: int,
    bloque_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Obtiene estadísticas de acierto por tema."""
    
    return test_service.estadisticas_por_tema(db, usuario_id, bloque_id)


@router.post("/feedback")
def generar_feedback(
    sesion_id: int,
    db: Session = Depends(get_db)
):
    """Genera feedback personalizado para un test completado."""
    
    from app.models.respuesta import SesionTest, Respuesta
    
    sesion = db.query(SesionTest).filter(SesionTest.id == sesion_id).first()
    
    if not sesion or not sesion.completado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sesión no encontrada o no completada"
        )
    
    respuestas = db.query(Respuesta).filter(Respuesta.sesion_id == sesion_id).all()
    
    resultados = []
    for r in respuestas:
        pregunta = db.query(Pregunta).filter(Pregunta.id == r.pregunta_id).first()
        resultados.append({
            "enunciado": pregunta.contenido.get("enunciado") if pregunta else "",
            "correcta": r.correcta,
            "concepto": pregunta.contenido.get("concepto_clave") if pregunta else ""
        })
    
    feedback = llm_service.generar_feedback(resultados, sesion.puntuacion)
    
    return {"feedback": feedback}
@router.post("/reportar")
def reportar_pregunta(
    pregunta_id: int,
    usuario_id: int,
    comentario: str = None,
    db: Session = Depends(get_db)
):
    """Permite a un usuario reportar un error en una pregunta."""
    
    # Verificar que la pregunta existe
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")
    
    # Crear reporte
    reporte = Reporte(
        pregunta_id=pregunta_id,
        usuario_id=usuario_id,
        comentario=comentario
    )
    
    db.add(reporte)
    db.commit()
    
    return {"mensaje": "Reporte enviado", "reporte_id": reporte.id}