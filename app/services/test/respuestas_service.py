"""Servicio para gestión de respuestas."""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.pregunta import Pregunta
from app.models.respuesta import Respuesta, SesionTest
from app.models.tema import Bloque, Tema
from app.schemas.respuesta import SesionTestCreate


class RespuestasService:
    """Servicio para registrar y gestionar respuestas."""
    
    def crear_sesion(
        self,
        db: Session,
        usuario_id: int,
        sesion_data: SesionTestCreate
    ) -> SesionTest:
        """Crea una nueva sesión de test."""

        sesion = SesionTest(
            usuario_id=usuario_id,
            bloque_id=sesion_data.bloque_id,
            tema_id=sesion_data.tema_id,
            config={
                "num_preguntas": sesion_data.config.num_preguntas,
                "num_opciones": sesion_data.config.num_opciones
            },
            completado=False
        )

        db.add(sesion)
        db.commit()
        db.refresh(sesion)

        return sesion
    
    def registrar(
        self,
        db: Session,
        usuario_id: int,
        sesion_id: int,
        pregunta_id: int,
        opcion_elegida: int,
        tiempo_respuesta: Optional[float] = None
    ) -> Respuesta:
        """Registra la respuesta de un usuario a una pregunta."""
        
        pregunta = db.query(Pregunta).filter(Pregunta.id == pregunta_id).first()
        
        if not pregunta:
            raise ValueError("Pregunta no encontrada")
        
        # Determinar si la respuesta es correcta
        opciones = pregunta.contenido.get("opciones", [])
        correcta = False
        if 0 <= opcion_elegida < len(opciones):
            correcta = opciones[opcion_elegida].get("correcta", False)
        
        # Verificar si ya existe una respuesta para esta pregunta en esta sesión
        respuesta_existente = db.query(Respuesta).filter(
            Respuesta.sesion_id == sesion_id,
            Respuesta.pregunta_id == pregunta_id
        ).first()
        
        if respuesta_existente:
            # Actualizar respuesta existente
            respuesta_existente.opcion_elegida = opcion_elegida
            respuesta_existente.correcta = correcta
            respuesta_existente.tiempo_respuesta = tiempo_respuesta
            db.commit()
            return respuesta_existente
        
        # Crear nueva respuesta
        respuesta = Respuesta(
            usuario_id=usuario_id,
            sesion_id=sesion_id,
            pregunta_id=pregunta_id,
            opcion_elegida=opcion_elegida,
            correcta=correcta,
            tiempo_respuesta=tiempo_respuesta
        )
        
        db.add(respuesta)
        db.commit()
        db.refresh(respuesta)
        
        return respuesta
    
    def finalizar_sesion(self, db: Session, sesion_id: int) -> dict:
        """Finaliza una sesión y calcula la puntuación."""
        
        sesion = db.query(SesionTest).filter(SesionTest.id == sesion_id).first()
        
        if not sesion:
            raise ValueError("Sesión no encontrada")
        
        respuestas = db.query(Respuesta).filter(
            Respuesta.sesion_id == sesion_id
        ).all()
        
        total = len(respuestas)
        correctas = sum(1 for r in respuestas if r.correcta)
        
        puntuacion = 0
        if total > 0:
            puntuacion = (correctas / total) * 100
        
        tiempo_total = sum(r.tiempo_respuesta or 0 for r in respuestas)
        
        # Actualizar sesión
        sesion.puntuacion = puntuacion
        sesion.completado = True
        db.commit()
        
        return {
            "sesion_id": sesion_id,
            "total_preguntas": total,
            "correctas": correctas,
            "puntuacion": round(puntuacion, 1),
            "tiempo_total": round(tiempo_total, 1)
        }
    
    def obtener_historial(
        self,
        db: Session,
        usuario_id: int,
        limite: int = 10
    ) -> List[dict]:
        """Obtiene el historial de tests de un usuario."""
        
        sesiones = db.query(SesionTest).filter(
            SesionTest.usuario_id == usuario_id,
            SesionTest.completado == True
        ).order_by(SesionTest.created_at.desc()).limit(limite).all()
        
        historial = []
        for sesion in sesiones:
            item = {
                "sesion_id": sesion.id,
                "fecha": sesion.created_at.isoformat(),
                "puntuacion": sesion.puntuacion,
                "tema_id": sesion.tema_id,
                "bloque_id": sesion.bloque_id
            }
            
            # Añadir nombre del tema o bloque
            if sesion.tema_id:
                tema = db.query(Tema).filter(Tema.id == sesion.tema_id).first()
                if tema:
                    item["nombre"] = f"Tema {tema.numero}: {tema.titulo}"
            elif sesion.bloque_id:
                bloque = db.query(Bloque).filter(Bloque.id == sesion.bloque_id).first()
                if bloque:
                    item["nombre"] = f"Bloque {bloque.numero}: {bloque.nombre}"
            
            historial.append(item)
        
        return historial
    
    def estadisticas_por_tema(
        self,
        db: Session,
        usuario_id: int,
        bloque_id: Optional[int] = None
    ) -> List[dict]:
        """Obtiene estadísticas de acierto por tema."""
        
        query = db.query(Tema)
        
        if bloque_id:
            query = query.filter(Tema.bloque_id == bloque_id)
        
        temas = query.all()
        estadisticas = []
        
        for tema in temas:
            preguntas_ids = db.query(Pregunta.id).filter(
                Pregunta.tema_id == tema.id
            ).all()
            preguntas_ids = [p[0] for p in preguntas_ids]
            
            if not preguntas_ids:
                continue
            
            respuestas = db.query(Respuesta).filter(
                Respuesta.usuario_id == usuario_id,
                Respuesta.pregunta_id.in_(preguntas_ids)
            ).all()
            
            total = len(respuestas)
            correctas = sum(1 for r in respuestas if r.correcta)
            
            porcentaje = 0
            if total > 0:
                porcentaje = (correctas / total) * 100
            
            estadisticas.append({
                "tema_id": tema.id,
                "numero": tema.numero,
                "titulo": tema.titulo,
                "total_respuestas": total,
                "correctas": correctas,
                "porcentaje": round(porcentaje, 1)
            })
        
        return estadisticas