from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta, Reporte
from app.schemas.tema import TemarioCreate, BloqueCreate, TemaCreate
from app.schemas.pregunta import PreguntaCreate
from app.services.llm_service import llm_service


router = APIRouter(prefix="/admin", tags=["admin"])


# --- Temarios ---

@router.post("/temarios")
def crear_temario(temario_data: TemarioCreate, db: Session = Depends(get_db)):
    """Crea un nuevo temario."""
    
    temario = Temario(
        nombre=temario_data.nombre,
        descripcion=temario_data.descripcion
    )
    
    db.add(temario)
    db.commit()
    db.refresh(temario)
    
    return {"id": temario.id, "nombre": temario.nombre}


@router.get("/temarios")
def listar_temarios(db: Session = Depends(get_db)):
    """Lista todos los temarios."""
    
    temarios = db.query(Temario).all()
    
    return [
        {"id": t.id, "nombre": t.nombre, "descripcion": t.descripcion}
        for t in temarios
    ]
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

# --- Bloques ---

@router.post("/bloques")
def crear_bloque(bloque_data: BloqueCreate, db: Session = Depends(get_db)):
    """Crea un nuevo bloque."""
    
    bloque = Bloque(
        temario_id=bloque_data.temario_id,
        numero=bloque_data.numero,
        nombre=bloque_data.nombre,
        descripcion=bloque_data.descripcion,
        orden=bloque_data.orden or bloque_data.numero
    )
    
    db.add(bloque)
    db.commit()
    db.refresh(bloque)
    
    return {"id": bloque.id, "nombre": bloque.nombre}


# --- Temas ---

@router.post("/temas")
def crear_tema(tema_data: TemaCreate, db: Session = Depends(get_db)):
    """Crea un nuevo tema."""
    
    tema = Tema(
        bloque_id=tema_data.bloque_id,
        numero=tema_data.numero,
        titulo=tema_data.titulo,
        conceptos_clave=tema_data.conceptos_clave,
        orden=tema_data.orden or tema_data.numero
    )
    
    db.add(tema)
    db.commit()
    db.refresh(tema)
    
    return {"id": tema.id, "titulo": tema.titulo}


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
    num_opciones: int = 4,
    db: Session = Depends(get_db)
):
    """Genera preguntas para un tema, las valida y aprueba automáticamente las válidas."""
    
    tema = db.query(Tema).filter(Tema.id == tema_id).first()
    
    if not tema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tema no encontrado"
        )
    
    if not tema.conceptos_clave:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El tema no tiene conceptos clave. Genera los conceptos primero."
        )
    
    # Obtener bloque y temario
    bloque = db.query(Bloque).filter(Bloque.id == tema.bloque_id).first()
    nombre_bloque = bloque.nombre if bloque else None
    nombre_temario = None
    if bloque:
        temario = db.query(Temario).filter(Temario.id == bloque.temario_id).first()
        nombre_temario = temario.nombre if temario else None
    # Obtener temario_id
    temario_id = None
    if bloque:
        temario_id = bloque.temario_id
    # Obtener preguntas de ejemplo para este tema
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
    
    # Generar preguntas
    preguntas_generadas = llm_service.generar_preguntas(
        titulo_tema=tema.titulo,
        conceptos=tema.conceptos_clave,
        nombre_bloque=nombre_bloque,
        nombre_temario=nombre_temario,
        ejemplos_reales=ejemplos_reales if ejemplos_reales else None,
        num_preguntas=num_preguntas,
        num_opciones=num_opciones
    )
    
    # Guardar, validar y aprobar automáticamente
    aprobadas = 0
    pendientes = 0
    resultados = []
    
    for p in preguntas_generadas:
        # Validar con Anthropic
        validacion = llm_service.validar_pregunta(
            pregunta=p,
            titulo_tema=tema.titulo,
            nombre_bloque=nombre_bloque,
            nombre_temario=nombre_temario,
            ejemplos_reales=ejemplos_reales if ejemplos_reales else None
        )
        
        # Decidir estado según validación
        if validacion.get("valida", False) and validacion.get("confianza", 0) >= 0.8:
            estado = "aprobada"
            activa = True
            aprobadas += 1
        else:
            estado = "pendiente"
            activa = False
            pendientes += 1
        
        pregunta = Pregunta(
            temario_id=temario_id,
            tema_id=tema_id,
            contenido=p,
            estado=estado,
            activa=activa,
            validacion_llm=validacion
        )
        db.add(pregunta)
        
        resultados.append({
            "enunciado": p.get("enunciado", "")[:50] + "...",
            "estado": estado,
            "validacion": validacion
        })
    
    db.commit()
    
    return {
        "tema_id": tema_id,
        "temario": nombre_temario,
        "bloque": nombre_bloque,
        "total": len(preguntas_generadas),
        "aprobadas": aprobadas,
        "pendientes_revision": pendientes,
        "ejemplos_usados": len(ejemplos_reales),
        "resultados": resultados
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
    
    return pregunta.contenido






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