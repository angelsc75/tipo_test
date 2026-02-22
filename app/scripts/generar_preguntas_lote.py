"""
Script para generar preguntas en lote para temas específicos.

Ejecutar desde la raíz del proyecto:
python -m app.scripts.generar_preguntas_lote
"""

import sys
import time
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta
from app.services import llm_service


# Configuración: qué generar
CONFIGURACION = [
    #{"temario": "Técnico", "bloque": 4, "preguntas_por_tema": 25},
    
    #{"temario": "Administrativo", "bloque": 1, "preguntas_por_tema": 25},
    #{"temario": "Administrativo", "bloque": 2, "preguntas_por_tema": 25},
    {"temario": "Museos", "bloque": 1, "preguntas_por_tema": 25},
]


def generar_para_tema(db, tema, temario, bloque, num_preguntas):
    """Genera preguntas para un tema específico."""
    
    print(f"\n  📝 Tema {tema.numero}: {tema.titulo[:50]}...")
    
    # Verificar si ya tiene conceptos
    if not tema.conceptos_clave:
        print(f"    🔍 Generando conceptos...")
        resultado = llm_service.extraer_conceptos(
            titulo_tema=tema.titulo,
            nombre_bloque=bloque.nombre,
            nombre_temario=temario.nombre
        )
        tema.conceptos_clave = resultado.get("conceptos", [])
        db.commit()
        print(f"    ✓ {len(tema.conceptos_clave)} conceptos generados")
    else:
        print(f"    ✓ Ya tiene {len(tema.conceptos_clave)} conceptos")
    
    # Obtener ejemplos reales
    ejemplos_db = db.query(Pregunta).filter(
        Pregunta.tema_id == tema.id,
        Pregunta.activa == True
    ).limit(5).all()
    
    ejemplos_reales = []
    for ej in ejemplos_db:
        if ej.contenido.get("es_ejemplo"):
            ejemplos_reales.append({
                "enunciado": ej.contenido.get("enunciado"),
                "opciones": ej.contenido.get("opciones")
            })
    
    # Generar preguntas
    print(f"    ✨ Generando {num_preguntas} preguntas...")
    
    try:
        preguntas_generadas = llm_service.generar_preguntas(
            titulo_tema=tema.titulo,
            conceptos=tema.conceptos_clave,
            nombre_bloque=bloque.nombre,
            nombre_temario=temario.nombre,
            ejemplos_reales=ejemplos_reales if ejemplos_reales else None,
            num_preguntas=num_preguntas
        )
    except Exception as e:
        print(f"    ❌ Error generando: {e}")
        return 0, 0
    
    # Guardar y validar
    aprobadas = 0
    pendientes = 0
    
    for p in preguntas_generadas:
        pregunta = Pregunta(
            tema_id=tema.id,
            temario_id=temario.id,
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
        try:
            validacion = llm_service.validar_pregunta(
                pregunta=pregunta.contenido,
                titulo_tema=tema.titulo,
                nombre_bloque=bloque.nombre,
                nombre_temario=temario.nombre,
                ejemplos_reales=ejemplos_reales if ejemplos_reales else None
            )
            pregunta.validacion_llm = validacion
            
            if validacion.get('valida') and validacion.get('confianza', 0) >= 0.85:
                pregunta.estado = "aprobada"
                pregunta.activa = True
                aprobadas += 1
            else:
                pendientes += 1
        except Exception as e:
            print(f"    ⚠️ Error validando: {e}")
            pendientes += 1
    
    db.commit()
    print(f"    ✓ Completado: {aprobadas} aprobadas, {pendientes} pendientes")
    
    return aprobadas, pendientes


def ejecutar():
    db = SessionLocal()
    
    try:
        total_aprobadas = 0
        total_pendientes = 0
        
        for config in CONFIGURACION:
            # Buscar temario
            temario = db.query(Temario).filter(
                Temario.nombre.ilike(f"%{config['temario']}%")
            ).first()
            
            if not temario:
                print(f"❌ Temario '{config['temario']}' no encontrado")
                continue
            
            # Buscar bloque
            bloque = db.query(Bloque).filter(
                Bloque.temario_id == temario.id,
                Bloque.numero == config['bloque']
            ).first()
            
            if not bloque:
                print(f"❌ Bloque {config['bloque']} no encontrado en {temario.nombre}")
                continue
            
            print(f"\n{'='*60}")
            print(f"📚 {temario.nombre}")
            print(f"📁 Bloque {bloque.numero}: {bloque.nombre}")
            print(f"{'='*60}")
            
            # Obtener temas del bloque
            temas = db.query(Tema).filter(
                Tema.bloque_id == bloque.id
            ).order_by(Tema.numero).all()
            
            for tema in temas:
                aprobadas, pendientes = generar_para_tema(
                    db, tema, temario, bloque, config['preguntas_por_tema']
                )
                total_aprobadas += aprobadas
                total_pendientes += pendientes
                
                # Pausa para no saturar las APIs
                time.sleep(2)
        
        print(f"\n{'='*60}")
        print(f"✅ RESUMEN FINAL:")
        print(f"   Aprobadas automáticamente: {total_aprobadas}")
        print(f"   Pendientes de revisión: {total_pendientes}")
        print(f"   Total generadas: {total_aprobadas + total_pendientes}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    ejecutar()