from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta, Reporte
from app.schemas.tema import TemarioCreate, BloqueCreate, TemaCreate, TemaUpdate
from app.schemas.pregunta import PreguntaCreate, PreguntaUpdate, OpcionCreate, PreguntaContenido
from app.services import llm_service
from app.models.usuario import Usuario
from pydantic import BaseModel
from typing import Optional, List



router = APIRouter(prefix="/admin", tags=["admin"])


# --- Temarios ---

# CRUD Temarios

@router.post("/temarios")
def crear_temario(
    nombre: str,
    descripcion: str = None,
    db: Session = Depends(get_db)
):
    """Crea un nuevo temario."""
    
    temario = Temario(
        nombre=nombre,
        descripcion=descripcion
    )
    db.add(temario)
    db.commit()
    db.refresh(temario)
    
    return {
        "id": temario.id,
        "nombre": temario.nombre,
        "descripcion": temario.descripcion,
        "mensaje": "Temario creado"
    }


@router.put("/temarios/{temario_id}")
def editar_temario(
    temario_id: int,
    nombre: str = None,
    descripcion: str = None,
    config_examen: dict = None,
    db: Session = Depends(get_db)
):
    """Edita un temario existente."""
    
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    
    if not temario:
        raise HTTPException(status_code=404, detail="Temario no encontrado")
    
    if nombre is not None:
        temario.nombre = nombre
    if descripcion is not None:
        temario.descripcion = descripcion
    if config_examen is not None:
        temario.config_examen = config_examen
    
    db.commit()
    db.refresh(temario)
    
    return {
        "id": temario.id,
        "nombre": temario.nombre,
        "descripcion": temario.descripcion,
        "config_examen": temario.config_examen,
        "mensaje": "Temario actualizado"
    }


@router.delete("/temarios/{temario_id}")
def eliminar_temario(
    temario_id: int,
    db: Session = Depends(get_db)
):
    """Elimina un temario y todos sus bloques, temas y preguntas."""
    
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    
    if not temario:
        raise HTTPException(status_code=404, detail="Temario no encontrado")
    
    # Verificar si hay usuarios con este temario asignado
    usuarios_con_temario = db.query(Usuario).filter(Usuario.temario_id == temario_id).count()
    
    if usuarios_con_temario > 0:
        raise HTTPException(
            status_code=400,
            detail=f"No se puede eliminar: hay {usuarios_con_temario} usuarios con este temario asignado"
        )
    
    # Eliminar preguntas del temario
    db.query(Pregunta).filter(Pregunta.temario_id == temario_id).delete()
    
    # Obtener bloques para eliminar temas
    bloques = db.query(Bloque).filter(Bloque.temario_id == temario_id).all()
    for bloque in bloques:
        db.query(Tema).filter(Tema.bloque_id == bloque.id).delete()
    
    # Eliminar bloques
    db.query(Bloque).filter(Bloque.temario_id == temario_id).delete()
    
    # Eliminar temario
    db.delete(temario)
    db.commit()
    
    return {"mensaje": "Temario eliminado", "temario_id": temario_id}


@router.get("/temarios/{temario_id}")
def obtener_temario(
    temario_id: int,
    db: Session = Depends(get_db)
):
    """Obtiene un temario con sus estadísticas."""
    
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    
    if not temario:
        raise HTTPException(status_code=404, detail="Temario no encontrado")
    
    # Contar bloques, temas y preguntas
    num_bloques = db.query(Bloque).filter(Bloque.temario_id == temario_id).count()
    
    bloques = db.query(Bloque).filter(Bloque.temario_id == temario_id).all()
    bloques_ids = [b.id for b in bloques]
    
    num_temas = db.query(Tema).filter(Tema.bloque_id.in_(bloques_ids)).count() if bloques_ids else 0
    num_preguntas = db.query(Pregunta).filter(Pregunta.temario_id == temario_id).count()
    num_preguntas_activas = db.query(Pregunta).filter(
        Pregunta.temario_id == temario_id,
        Pregunta.activa == True
    ).count()
    
    return {
        "id": temario.id,
        "nombre": temario.nombre,
        "descripcion": temario.descripcion,
        "config_examen": temario.config_examen,
        "estadisticas": {
            "num_bloques": num_bloques,
            "num_temas": num_temas,
            "num_preguntas": num_preguntas,
            "num_preguntas_activas": num_preguntas_activas
        }
    }
@router.put("/temarios/{temario_id}/config-examen")
def configurar_examen(
    temario_id: int,
    config: dict,
    db: Session = Depends(get_db)
):
    """Configura el simulacro de examen de un temario."""
    
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    
    if not temario:
        raise HTTPException(status_code=404, detail="Temario no encontrado")
    
    temario.config_examen = config
    db.commit()
    
    return {"mensaje": "Configuración guardada", "config_examen": config}   
# CRUD Bloques

@router.post("/bloques")
def crear_bloque(
    temario_id: int,
    numero: int,
    nombre: str,
    db: Session = Depends(get_db)
):
    """Crea un nuevo bloque en un temario."""
    
    # Verificar que el temario existe
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    if not temario:
        raise HTTPException(status_code=404, detail="Temario no encontrado")
    
    # Verificar que no existe un bloque con ese número en el temario
    bloque_existente = db.query(Bloque).filter(
        Bloque.temario_id == temario_id,
        Bloque.numero == numero
    ).first()
    
    if bloque_existente:
        raise HTTPException(
            status_code=400,
            detail=f"Ya existe el bloque {numero} en este temario"
        )
    
    bloque = Bloque(
        temario_id=temario_id,
        numero=numero,
        nombre=nombre,
        orden=numero
    )
    db.add(bloque)
    db.commit()
    db.refresh(bloque)
    
    return {
        "id": bloque.id,
        "temario_id": bloque.temario_id,
        "numero": bloque.numero,
        "nombre": bloque.nombre,
        "mensaje": "Bloque creado"
    }


@router.put("/bloques/{bloque_id}")
def editar_bloque(
    bloque_id: int,
    numero: int = None,
    nombre: str = None,
    db: Session = Depends(get_db)
):
    """Edita un bloque existente."""
    
    bloque = db.query(Bloque).filter(Bloque.id == bloque_id).first()
    
    if not bloque:
        raise HTTPException(status_code=404, detail="Bloque no encontrado")
    
    if numero is not None:
        # Verificar que no existe otro bloque con ese número
        bloque_existente = db.query(Bloque).filter(
            Bloque.temario_id == bloque.temario_id,
            Bloque.numero == numero,
            Bloque.id != bloque_id
        ).first()
        
        if bloque_existente:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe el bloque {numero} en este temario"
            )
        
        bloque.numero = numero
        bloque.orden = numero
    
    if nombre is not None:
        bloque.nombre = nombre
    
    db.commit()
    db.refresh(bloque)
    
    return {
        "id": bloque.id,
        "temario_id": bloque.temario_id,
        "numero": bloque.numero,
        "nombre": bloque.nombre,
        "mensaje": "Bloque actualizado"
    }


@router.delete("/bloques/{bloque_id}")
def eliminar_bloque(
    bloque_id: int,
    db: Session = Depends(get_db)
):
    """Elimina un bloque y todos sus temas y preguntas."""
    
    bloque = db.query(Bloque).filter(Bloque.id == bloque_id).first()
    
    if not bloque:
        raise HTTPException(status_code=404, detail="Bloque no encontrado")
    
    # Obtener temas del bloque
    temas = db.query(Tema).filter(Tema.bloque_id == bloque_id).all()
    temas_ids = [t.id for t in temas]
    
    # Eliminar preguntas de los temas
    if temas_ids:
        db.query(Pregunta).filter(Pregunta.tema_id.in_(temas_ids)).delete(synchronize_session=False)
    
    # Eliminar temas
    db.query(Tema).filter(Tema.bloque_id == bloque_id).delete()
    
    # Eliminar bloque
    db.delete(bloque)
    db.commit()
    
    return {"mensaje": "Bloque eliminado", "bloque_id": bloque_id}


@router.get("/bloques/{bloque_id}")
def obtener_bloque(
    bloque_id: int,
    db: Session = Depends(get_db)
):
    """Obtiene un bloque con sus estadísticas."""
    
    bloque = db.query(Bloque).filter(Bloque.id == bloque_id).first()
    
    if not bloque:
        raise HTTPException(status_code=404, detail="Bloque no encontrado")
    
    # Contar temas y preguntas
    temas = db.query(Tema).filter(Tema.bloque_id == bloque_id).all()
    temas_ids = [t.id for t in temas]
    
    num_preguntas = 0
    num_preguntas_activas = 0
    if temas_ids:
        num_preguntas = db.query(Pregunta).filter(Pregunta.tema_id.in_(temas_ids)).count()
        num_preguntas_activas = db.query(Pregunta).filter(
            Pregunta.tema_id.in_(temas_ids),
            Pregunta.activa == True
        ).count()
    
    return {
        "id": bloque.id,
        "temario_id": bloque.temario_id,
        "numero": bloque.numero,
        "nombre": bloque.nombre,
        "estadisticas": {
            "num_temas": len(temas),
            "num_preguntas": num_preguntas,
            "num_preguntas_activas": num_preguntas_activas
        }
    }
    
@router.post("/temas")
def crear_tema(
    bloque_id: int,
    numero: int,
    titulo: str,
    conceptos_clave: list = None,
    db: Session = Depends(get_db)
):
    """Crea un nuevo tema en un bloque."""
    
    # Verificar que el bloque existe
    bloque = db.query(Bloque).filter(Bloque.id == bloque_id).first()
    if not bloque:
        raise HTTPException(status_code=404, detail="Bloque no encontrado")
    
    # Verificar que no existe un tema con ese número en el bloque
    tema_existente = db.query(Tema).filter(
        Tema.bloque_id == bloque_id,
        Tema.numero == numero
    ).first()
    
    if tema_existente:
        raise HTTPException(
            status_code=400,
            detail=f"Ya existe el tema {numero} en este bloque"
        )
    
    tema = Tema(
        bloque_id=bloque_id,
        numero=numero,
        titulo=titulo,
        conceptos_clave=conceptos_clave or [],
        orden=numero
    )
    db.add(tema)
    db.commit()
    db.refresh(tema)
    
    return {
        "id": tema.id,
        "bloque_id": tema.bloque_id,
        "numero": tema.numero,
        "titulo": tema.titulo,
        "conceptos_clave": tema.conceptos_clave,
        "mensaje": "Tema creado"
    }


@router.put("/temas/{tema_id}")
def editar_tema(
    tema_id: int,
    tema_data: TemaUpdate,
    db: Session = Depends(get_db)
):
    """Edita un tema existente."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(status_code=404, detail="Tema no encontrado")
    
    if tema_data.numero is not None:
        # Verificar que no existe otro tema con ese número
        tema_existente = db.query(Tema).filter(
            Tema.bloque_id == tema.bloque_id,
            Tema.numero == tema_data.numero,
            Tema.id != tema_id
        ).first()
        
        if tema_existente:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe el tema {tema_data.numero} en este bloque"
            )
        
        tema.numero = tema_data.numero
        tema.orden = tema_data.numero
    
    if tema_data.titulo is not None:
        tema.titulo = tema_data.titulo
    
    if tema_data.conceptos_clave is not None:
        tema.conceptos_clave = tema_data.conceptos_clave
    
    db.commit()
    db.refresh(tema)
    
    return {
        "id": tema.id,
        "bloque_id": tema.bloque_id,
        "numero": tema.numero,
        "titulo": tema.titulo,
        "conceptos_clave": tema.conceptos_clave,
        "mensaje": "Tema actualizado"
    }


@router.delete("/temas/{tema_id}")
def eliminar_tema(
    tema_id: int,
    db: Session = Depends(get_db)
):
    """Elimina un tema y todas sus preguntas."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(status_code=404, detail="Tema no encontrado")
    
    # Eliminar preguntas del tema
    db.query(Pregunta).filter(Pregunta.tema_id == tema_id).delete()
    
    # Eliminar tema
    db.delete(tema)
    db.commit()
    
    return {"mensaje": "Tema eliminado", "tema_id": tema_id}   
    
@router.get("/tema")
def buscar_tema(
    temario_id: int,
    bloque_num: int,
    tema_num: int,
    db: Session = Depends(get_db)
):
    """Busca un tema por temario, número de bloque y número de tema."""
    
    bloque = db.query(Bloque).filter(
        Bloque.temario_id == temario_id,
        Bloque.numero == bloque_num
    ).first()
    
    if not bloque:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bloque {bloque_num} no encontrado en temario {temario_id}"
        )
    
    tema = db.query(Tema).filter(
        Tema.bloque_id == bloque.id,
        Tema.numero == tema_num
    ).first()
    
    if not tema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tema {tema_num} no encontrado en bloque {bloque_num}"
        )
    
    # Obtener nombre del temario
    temario = db.query(Temario).filter(Temario.id == temario_id).first()
    
    return {
        "tema_id": tema.id,
        "temario": temario.nombre if temario else None,
        "bloque_num": bloque.numero,
        "bloque_nombre": bloque.nombre,
        "tema_num": tema.numero,
        "titulo": tema.titulo,
        "conceptos_clave": tema.conceptos_clave
    }

@router.get("/temas/{tema_id}")
def obtener_tema(
    tema_id: int,
    db: Session = Depends(get_db)
):
    """Obtiene un tema con sus estadísticas."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(status_code=404, detail="Tema no encontrado")
    
    # Contar preguntas
    num_preguntas = db.query(Pregunta).filter(Pregunta.tema_id == tema_id).count()
    num_preguntas_activas = db.query(Pregunta).filter(
        Pregunta.tema_id == tema_id,
        Pregunta.activa == True
    ).count()
    num_preguntas_pendientes = db.query(Pregunta).filter(
        Pregunta.tema_id == tema_id,
        Pregunta.estado == "pendiente"
    ).count()
    
    return {
        "id": tema.id,
        "bloque_id": tema.bloque_id,
        "numero": tema.numero,
        "titulo": tema.titulo,
        "conceptos_clave": tema.conceptos_clave,
        "estadisticas": {
            "num_preguntas": num_preguntas,
            "num_preguntas_activas": num_preguntas_activas,
            "num_preguntas_pendientes": num_preguntas_pendientes
        }
    }





@router.post("/temas/{tema_id}/conceptos")
def generar_conceptos(
    tema_id: int,
    db: Session = Depends(get_db)
):
    """Analiza el título del tema y genera conceptos clave proporcionalmente."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tema no encontrado"
        )
    
    # Obtener bloque y temario
    bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
    nombre_bloque = bloque.nombre if bloque else None
    
    nombre_temario = None
    if bloque:
        temario = db.query(Temario).filter(Temario.id == bloque.temario_id).first()
        nombre_temario = temario.nombre if temario else None
    
    resultado = llm_service.extraer_conceptos(
        tema.titulo,
        nombre_bloque=nombre_bloque,
        nombre_temario=nombre_temario
    )
    
    # Guardar solo la lista de conceptos en el tema
    tema.conceptos_clave = resultado.get("conceptos", [])
    db.commit()
    
    return {
        "tema_id": tema_id,
        "titulo": tema.titulo,
        "temario": nombre_temario,
        "bloque": nombre_bloque,
        "analisis": resultado.get("analisis"),
        "conceptos_por_epigrafe": resultado.get("conceptos_por_epigrafe"),
        "total_conceptos": resultado.get("total_conceptos"),
        "conceptos": resultado.get("conceptos")
    }


# --- Preguntas ---

@router.post("/temas/{tema_id}/preguntas")
def generar_preguntas(
    tema_id: int,
    num_preguntas: int = 10,
    db: Session = Depends(get_db)
):
    """Genera preguntas para un tema usando LLM."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tema no encontrado"
        )
    
    # Verificar que tiene conceptos
    conceptos = tema.conceptos_clave
    if not conceptos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El tema no tiene conceptos clave. Genera los conceptos primero."
        )
    
    # Obtener bloque y temario
    bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
    nombre_bloque = bloque.nombre if bloque else None
    temario_id = bloque.temario_id if bloque else None
    
    nombre_temario = None
    if bloque:
        temario = db.query(Temario).filter(Temario.id == bloque.temario_id).first()
        nombre_temario = temario.nombre if temario else None
    
    # Obtener ejemplos reales del tema (si los hay)
    ejemplos_db = db.query(Pregunta).filter(
        Pregunta.tema_id == tema_id,
        Pregunta.activa == True
    ).limit(5).all()
    
    ejemplos_reales = []
    for ej in ejemplos_db:
        ejemplos_reales.append({
            "enunciado": ej.contenido.get("enunciado"),
            "opciones": ej.contenido.get("opciones")
        })
    
    # Generar preguntas con LLM
    preguntas_generadas = llm_service.generar_preguntas(
        titulo_tema=tema.titulo,
        conceptos=conceptos,
        nombre_bloque=nombre_bloque,
        nombre_temario=nombre_temario,
        ejemplos_reales=ejemplos_reales if ejemplos_reales else None,
        num_preguntas=num_preguntas
    )
    
    # Guardar preguntas y validarlas
    aprobadas_auto = 0
    pendientes_revision = 0
    
    for p in preguntas_generadas:
        # Crear pregunta
        pregunta = Pregunta(
            tema_id=tema_id,
            temario_id=temario_id,
            contenido={
                "enunciado": p.get("enunciado"),
                "opciones": p.get("opciones"),
                "explicacion": p.get("explicacion"),
                "concepto_clave": p.get("concepto_clave")
            },
            estado="pendiente",
            activa=False
        )
        db.add(pregunta)
        db.flush()
        
        # Validar con Anthropic
        validacion = llm_service.validar_pregunta(
            pregunta=pregunta.contenido,
            titulo_tema=tema.titulo,
            nombre_bloque=nombre_bloque,
            nombre_temario=nombre_temario,
            ejemplos_reales=ejemplos_reales if ejemplos_reales else None
        )
        
        pregunta.validacion_llm = validacion
        
        # Auto-aprobar si tiene alta confianza
        if validacion.get('valida') and validacion.get('confianza', 0) >= 0.85:
            pregunta.estado = "aprobada"
            pregunta.activa = True
            aprobadas_auto += 1
        else:
            pendientes_revision += 1
    
    db.commit()
    
    return {
        "tema_id": tema_id,
        "tema": tema.titulo,
        "mensaje": f"Se generaron {len(preguntas_generadas)} preguntas",
        "resumen": {
            "total_generadas": len(preguntas_generadas),
            "aprobadas_auto": aprobadas_auto,
            "pendientes_revision": pendientes_revision
        }
    }
# CRUD Preguntas (complemento a los existentes)

@router.put("/preguntas/{pregunta_id}")
def editar_pregunta(
    pregunta_id: int,
    pregunta_data: PreguntaUpdate,
    db: Session = Depends(get_db)
):
    """Edita una pregunta existente."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")
    
    if pregunta_data.contenido is not None:
        # Validar estructura básica del contenido
        if "enunciado" not in pregunta_data.contenido:
            raise HTTPException(status_code=400, detail="El contenido debe tener 'enunciado'")
        if "opciones" not in pregunta_data.contenido:
            raise HTTPException(status_code=400, detail="El contenido debe tener 'opciones'")
        
        pregunta.contenido = pregunta_data.contenido
    
    if pregunta_data.estado is not None:
        if pregunta_data.estado not in ["pendiente", "aprobada", "rechazada"]:
            raise HTTPException(status_code=400, detail="Estado debe ser: pendiente, aprobada o rechazada")
        pregunta.estado = pregunta_data.estado
    
    if pregunta_data.activa is not None:
        pregunta.activa = pregunta_data.activa
    
    db.commit()
    db.refresh(pregunta)
    
    return {
        "id": pregunta.id,
        "tema_id": pregunta.tema_id,
        "contenido": pregunta.contenido,
        "estado": pregunta.estado,
        "activa": pregunta.activa,
        "mensaje": "Pregunta actualizada"
    }

@router.delete("/preguntas/{pregunta_id}")
def eliminar_pregunta(
    pregunta_id: int,
    db: Session = Depends(get_db)
):
    """Elimina una pregunta."""
    from app.models.respuesta import Respuesta
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")
    
    # Verificar si tiene respuestas
    num_respuestas = db.query(Respuesta).filter(Respuesta.pregunta_id == pregunta_id).count()
    
    if num_respuestas > 0:
        raise HTTPException(
            status_code=400,
            detail=f"No se puede eliminar: la pregunta tiene {num_respuestas} respuestas registradas. Puedes desactivarla en su lugar."
        )
    
    # Eliminar reportes asociados
    from app.models.pregunta import Reporte
    db.query(Reporte).filter(Reporte.pregunta_id == pregunta_id).delete()
    
    # Eliminar pregunta
    db.delete(pregunta)
    db.commit()
    
    return {"mensaje": "Pregunta eliminada", "pregunta_id": pregunta_id}


@router.post("/preguntas")
def crear_pregunta(
    pregunta_data: PreguntaCreate,
    db: Session = Depends(get_db)
):
    """Crea una pregunta manualmente."""
    
    # Verificar que el tema existe
    tema = db.query(Tema).filter(Tema.id == pregunta_data.tema_id).first()
    if not tema:
        raise HTTPException(status_code=404, detail="Tema no encontrado")
    
    # Obtener temario_id
    bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
    temario_id = bloque.temario_id if bloque else None
    
    # Convertir opciones a dict
    opciones = [op.model_dump() for op in pregunta_data.opciones]
    
    # Validar opciones
    if len(opciones) < 2:
        raise HTTPException(status_code=400, detail="Debe haber al menos 2 opciones")
    
    correctas = sum(1 for op in opciones if op.get("correcta", False))
    if correctas != 1:
        raise HTTPException(status_code=400, detail="Debe haber exactamente 1 opción correcta")
    
    contenido = {
        "enunciado": pregunta_data.enunciado,
        "opciones": opciones,
        "explicacion": pregunta_data.explicacion
    }
    
    pregunta = Pregunta(
        tema_id=pregunta_data.tema_id,
        temario_id=temario_id,
        contenido=contenido,
        estado="pendiente",
        activa=False
    )
    
    db.add(pregunta)
    db.commit()
    db.refresh(pregunta)
    
    return {
        "id": pregunta.id,
        "tema_id": pregunta.tema_id,
        "contenido": pregunta.contenido,
        "estado": pregunta.estado,
        "mensaje": "Pregunta creada"
    }
@router.get("/preguntas/filtrar")
def filtrar_preguntas(
    estado: str = None,
    temario_id: int = None,
    tema_id: int = None,
    busqueda: str = None,
    db: Session = Depends(get_db)
):
    """Filtra preguntas por estado, temario, tema y/o texto."""
    
    query = db.query(Pregunta)
    
    if estado:
        query = query.filter(Pregunta.estado == estado)
    
    if temario_id:
        query = query.filter(Pregunta.temario_id == temario_id)
    
    if tema_id:
        query = query.filter(Pregunta.tema_id == tema_id)
    
    preguntas = query.order_by(Pregunta.id.desc()).all()
    
    resultado = []
    for p in preguntas:
        enunciado = p.contenido.get("enunciado", "")
        
        if busqueda and busqueda.lower() not in enunciado.lower():
            continue
        
        resultado.append({
            "id": p.id,
            "temario_id": p.temario_id,
            "tema_id": p.tema_id,
            "enunciado": enunciado,
            "opciones": p.contenido.get("opciones"),
            "explicacion": p.contenido.get("explicacion"),
            "estado": p.estado,
            "validacion_llm": p.validacion_llm,
            "created_at": p.created_at.isoformat()
        })
    
    return resultado
   
@router.get("/preguntas/pendientes")
def listar_pendientes(
    tema_id: int = None,
    busqueda: str = None,
    db: Session = Depends(get_db)
):
    """Lista preguntas pendientes de revisión."""
    
    query = db.query(Pregunta).filter(Pregunta.estado == "pendiente")
    
    if tema_id:
        query = query.filter(Pregunta.tema_id == tema_id)
    
    preguntas = query.all()
    
    resultado = []
    for p in preguntas:
        enunciado = p.contenido.get("enunciado", "")
        
        if busqueda and busqueda.lower() not in enunciado.lower():
            continue
        
        resultado.append({
            "id": p.id,
            "tema_id": p.tema_id,
            "enunciado": enunciado,
            "opciones": p.contenido.get("opciones"),
            "explicacion": p.contenido.get("explicacion"),
            "estado": p.estado,
            "validacion_llm": p.validacion_llm,
            "created_at": p.created_at.isoformat()
        })
    
    return resultado
    

@router.get("/preguntas/activas")
def listar_activas(db: Session = Depends(get_db)):
    """Lista todas las preguntas activas."""
    
    preguntas = db.query(Pregunta).filter(
        Pregunta.activa == True
    ).all()
    
    return [
        {
            "id": p.id,
            "tema_id": p.tema_id,
            "enunciado": p.contenido.get("enunciado"),
            "opciones": p.contenido.get("opciones"),
            "explicacion": p.contenido.get("explicacion"),
            "estado": p.estado,
            "validacion_llm": p.validacion_llm,
            "created_at": p.created_at.isoformat()
        }
        for p in preguntas
    ]
    
@router.post("/preguntas/{pregunta_id}/validar")
def validar_pregunta(
    pregunta_id: int,
    db: Session = Depends(get_db)
):
    """Valida una pregunta usando LLM y guarda el resultado."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada"
        )
    
    tema = db.query(Tema).filter(Tema.id == pregunta.tema_id).first()
    
    # Obtener bloque y temario
    nombre_bloque = None
    nombre_temario = None
    if tema:
        bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
        if bloque:
            nombre_bloque = bloque.nombre
            temario = db.query(Temario).filter(Temario.id == bloque.temario_id).first()
            if temario:
                nombre_temario = temario.nombre
    
    # Obtener ejemplos reales del tema
    ejemplos_reales = []
    if tema:
        ejemplos_db = db.query(Pregunta).filter(
            Pregunta.tema_id == tema.id,
            Pregunta.activa == True
        ).all()
        
        for ej in ejemplos_db:
            if ej.contenido.get("es_ejemplo"):
                ejemplos_reales.append({
                    "enunciado": ej.contenido.get("enunciado"),
                    "opciones": ej.contenido.get("opciones")
                })
    
    resultado = llm_service.validar_pregunta(
        pregunta=pregunta.contenido,
        titulo_tema=tema.titulo if tema else "",
        nombre_bloque=nombre_bloque,
        nombre_temario=nombre_temario,
        ejemplos_reales=ejemplos_reales if ejemplos_reales else None
    )
    
    # Guardar resultado de validación
    pregunta.validacion_llm = resultado
    db.commit()
    
    return {
        "pregunta_id": pregunta_id,
        "temario": nombre_temario,
        "bloque": nombre_bloque,
        "validacion": resultado
    }


@router.post("/temas/{tema_id}/validar-todas")
def validar_todas_preguntas(
    tema_id: int,
    db: Session = Depends(get_db)
):
    """Valida todas las preguntas pendientes de un tema."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tema no encontrado"
        )
    
    # Obtener bloque y temario
    bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
    nombre_bloque = bloque.nombre if bloque else None
    
    nombre_temario = None
    if bloque:
        temario = db.query(Temario).filter(Temario.id == bloque.temario_id).first()
        nombre_temario = temario.nombre if temario else None
    
    # Obtener ejemplos reales del tema
    ejemplos_db = db.query(Pregunta).filter(
        Pregunta.tema_id == tema_id,
        Pregunta.activa == True
    ).all()
    
    ejemplos_reales = []
    for ej in ejemplos_db:
        if ej.contenido.get("es_ejemplo"):
            ejemplos_reales.append({
                "enunciado": ej.contenido.get("enunciado"),
                "opciones": ej.contenido.get("opciones")
            })
    
    # Validar preguntas pendientes (sin validación previa)
    preguntas = db.query(Pregunta).filter(
        Pregunta.tema_id == tema_id,
        Pregunta.estado == "pendiente",
        Pregunta.validacion_llm.is_(None)
    ).all()
    
    if not preguntas:
        return {
            "tema_id": tema_id,
            "total": 0,
            "validas": 0,
            "mensaje": "No hay preguntas pendientes por validar",
            "resultados": []
        }
    
    resultados = []
    for p in preguntas:
        validacion = llm_service.validar_pregunta(
            pregunta=p.contenido,
            titulo_tema=tema.titulo,
            nombre_bloque=nombre_bloque,
            nombre_temario=nombre_temario,
            ejemplos_reales=ejemplos_reales if ejemplos_reales else None
        )
        
        # Guardar resultado
        p.validacion_llm = validacion
        
        resultados.append({
            "pregunta_id": p.id,
            "enunciado": p.contenido.get("enunciado", "")[:50] + "...",
            "valida": validacion.get("valida"),
            "confianza": validacion.get("confianza"),
            "problemas": validacion.get("problemas", [])
        })
    
    db.commit()
    
    return {
        "tema_id": tema_id,
        "temario": nombre_temario,
        "bloque": nombre_bloque,
        "total": len(resultados),
        "validas": sum(1 for r in resultados if r["valida"]),
        "resultados": resultados
    }


@router.patch("/preguntas/{pregunta_id}/activar")
def activar_pregunta(
    pregunta_id: int,
    activa: bool = True,
    db: Session = Depends(get_db)
):
    """Activa o desactiva una pregunta."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada"
        )
    
    pregunta.activa = activa
    db.commit()
    
    return {"pregunta_id": pregunta_id, "activa": activa}


@router.get("/preguntas/{tema_id}")
def listar_preguntas(
    tema_id: int,
    solo_activas: bool = False,
    db: Session = Depends(get_db)
):
    """Lista las preguntas de un tema."""
    
    query = db.query(Pregunta).filter(Pregunta.tema_id == tema_id)
    
    if solo_activas:
        query = query.filter(Pregunta.activa == True)
    
    preguntas = query.all()
    
    return [
        {
            "id": p.id,
            "enunciado": p.contenido.get("enunciado"),
            "opciones": p.contenido.get("opciones"),
            "activa": p.activa
        }
        for p in preguntas
    ]

@router.get("/pregunta/{pregunta_id}")
def obtener_pregunta(
    pregunta_id: int,
    db: Session = Depends(get_db)
):
    """Obtiene el detalle completo de una pregunta."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada"
        )
    
    return {
        "id": pregunta.id,
        "tema_id": pregunta.tema_id,
        "enunciado": pregunta.contenido.get("enunciado"),
        "opciones": pregunta.contenido.get("opciones"),
        "explicacion": pregunta.contenido.get("explicacion"),
        "estado": pregunta.estado,
        "activa": pregunta.activa,
        "validacion_llm": pregunta.validacion_llm
    }






@router.patch("/preguntas/{pregunta_id}/aprobar")
def aprobar_pregunta(pregunta_id: int, db: Session = Depends(get_db)):
    """Aprueba una pregunta y la activa."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")
    
    pregunta.estado = "aprobada"
    pregunta.activa = True
    db.commit()
    
    return {"mensaje": "Pregunta aprobada", "pregunta_id": pregunta_id}


@router.patch("/preguntas/{pregunta_id}/rechazar")
def rechazar_pregunta(pregunta_id: int, db: Session = Depends(get_db)):
    """Rechaza una pregunta."""
    
    pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
    
    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")
    
    pregunta.estado = "rechazada"
    pregunta.activa = False
    db.commit()
    
    return {"mensaje": "Pregunta rechazada", "pregunta_id": pregunta_id}


@router.get("/reportes")
def listar_reportes(
    estado: str = "pendiente",
    db: Session = Depends(get_db)
):
    """Lista reportes de usuarios."""
    
    reportes = db.query(Reporte).filter(Reporte.estado == estado).all()
    
    resultado = []
    for r in reportes:
        pregunta = db.query(Pregunta).filter(Pregunta.id == r.pregunta_id).first()
        resultado.append({
            "id": r.id,
            "pregunta_id": r.pregunta_id,
            "enunciado": pregunta.contenido.get("enunciado") if pregunta else None,
            "usuario_id": r.usuario_id,
            "comentario": r.comentario,
            "estado": r.estado,
            "created_at": r.created_at.isoformat()
        })
    
    return resultado


@router.patch("/reportes/{reporte_id}/resolver")
def resolver_reporte(reporte_id: int, db: Session = Depends(get_db)):
    """Marca un reporte como resuelto."""
    
    reporte = db.query(Reporte).filter(Reporte.id == reporte_id).first()
    
    if not reporte:
        raise HTTPException(status_code=404, detail="Reporte no encontrado")
    
    reporte.estado = "resuelto"
    db.commit()
    
    return {"mensaje": "Reporte resuelto", "reporte_id": reporte_id}