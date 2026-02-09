from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import random

from app.models.tema import Temario, Bloque, Tema
from app.models.pregunta import Pregunta
from app.models.respuesta import Respuesta, SesionTest
from app.schemas.respuesta import ConfigTest, SesionTestCreate


class TestService:
    def __init__(self):
        pass

    def obtener_preguntas_tema(
        self,
        db: Session,
        tema_id: int,
        num_preguntas: int = 10,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas aleatorias de un tema, evitando repetir las recientes."""
        
        # Obtener IDs de preguntas respondidas recientemente (últimas 50)
        preguntas_recientes = []
        if usuario_id:
            recientes = db.query(Respuesta.pregunta_id).filter(
                Respuesta.usuario_id == usuario_id
            ).order_by(Respuesta.created_at.desc()).limit(50).all()
            preguntas_recientes = [r[0] for r in recientes]
        
        # Obtener preguntas activas excluyendo las recientes
        query = db.query(Pregunta).filter(
            Pregunta.tema_id == tema_id,
            Pregunta.activa == True
        )
        
        if preguntas_recientes:
            query = query.filter(~Pregunta.id.in_(preguntas_recientes))
        
        preguntas = query.all()
        
        # Si no hay suficientes preguntas sin repetir, incluir todas
        if len(preguntas) < num_preguntas:
            preguntas = db.query(Pregunta).filter(
                Pregunta.tema_id == tema_id,
                Pregunta.activa == True
            ).all()
        
        if len(preguntas) <= num_preguntas:
            random.shuffle(preguntas)
            return preguntas
        
        return random.sample(preguntas, num_preguntas)

    def obtener_preguntas_bloque(
        self,
        db: Session,
        bloque_id: int,
        num_preguntas: int = 20,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas aleatorias de todos los temas de un bloque."""
        
        temas_ids = db.query(Tema.id).filter(Tema.bloque_id == bloque_id).all()
        temas_ids = [t[0] for t in temas_ids]
        
        # Obtener IDs de preguntas respondidas recientemente
        preguntas_recientes = []
        if usuario_id:
            recientes = db.query(Respuesta.pregunta_id).filter(
                Respuesta.usuario_id == usuario_id
            ).order_by(Respuesta.created_at.desc()).limit(50).all()
            preguntas_recientes = [r[0] for r in recientes]
        
        # Obtener preguntas excluyendo las recientes
        query = db.query(Pregunta).filter(
            Pregunta.tema_id.in_(temas_ids),
            Pregunta.activa == True
        )
        
        if preguntas_recientes:
            query = query.filter(~Pregunta.id.in_(preguntas_recientes))
        
        preguntas = query.all()
        
        # Si no hay suficientes, incluir todas
        if len(preguntas) < num_preguntas:
            preguntas = db.query(Pregunta).filter(
                Pregunta.tema_id.in_(temas_ids),
                Pregunta.activa == True
            ).all()
        
        if len(preguntas) <= num_preguntas:
            random.shuffle(preguntas)
            return preguntas
        
        return random.sample(preguntas, num_preguntas)

    def obtener_preguntas_temario(
        self,
        db: Session,
        temario_id: int,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas para un test completo de temario según config_examen."""
        
        from app.models.tema import Temario, Bloque
        
        temario = db.query(Temario).filter(Temario.id == temario_id).first()
        
        if not temario or not temario.config_examen:
            raise ValueError("Temario no encontrado o sin configuración de examen")
        
        config = temario.config_examen
        distribucion = config.get("distribucion", [])
        
        # Obtener preguntas recientes del usuario para evitar repeticiones
        preguntas_recientes = []
        if usuario_id:
            respuestas_recientes = db.query(Respuesta).filter(
                Respuesta.usuario_id == usuario_id
            ).order_by(Respuesta.id.desc()).limit(200).all()
            preguntas_recientes = [r.pregunta_id for r in respuestas_recientes]
        
        todas_preguntas = []
        
        for bloque_config in distribucion:
            bloque_num = bloque_config.get("bloque_num")
            num_preguntas = bloque_config.get("preguntas", 0)
            
            # Obtener el bloque
            bloque = db.query(Bloque).filter(
                Bloque.temario_id == temario_id,
                Bloque.numero == bloque_num
            ).first()
            
            if not bloque:
                continue
            
            # Obtener temas del bloque
            temas_ids = [t.id for t in bloque.temas]
            
            if not temas_ids:
                continue
            
            # Obtener preguntas activas del bloque
            query = db.query(Pregunta).filter(
                Pregunta.tema_id.in_(temas_ids),
                Pregunta.activa == True
            )
            
            # Excluir preguntas recientes si hay
            if preguntas_recientes:
                query = query.filter(~Pregunta.id.in_(preguntas_recientes))
            
            preguntas_bloque = query.all()
            
            # Si no hay suficientes sin repetir, incluir todas
            if len(preguntas_bloque) < num_preguntas:
                preguntas_bloque = db.query(Pregunta).filter(
                    Pregunta.tema_id.in_(temas_ids),
                    Pregunta.activa == True
                ).all()
            
            # Seleccionar aleatoriamente
            if len(preguntas_bloque) >= num_preguntas:
                seleccionadas = random.sample(preguntas_bloque, num_preguntas)
            else:
                seleccionadas = preguntas_bloque
            
            todas_preguntas.extend(seleccionadas)
        
        # Mezclar todas las preguntas
        random.shuffle(todas_preguntas)
        
        return todas_preguntas
    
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

    def registrar_respuesta(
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

        # Verificar si la respuesta es correcta
        opciones = pregunta.contenido.get("opciones", [])
        correcta = False
        
        if 0 <= opcion_elegida < len(opciones):
            correcta = opciones[opcion_elegida].get("correcta", False)

        respuesta = Respuesta(
            usuario_id=usuario_id,
            pregunta_id=pregunta_id,
            sesion_id=sesion_id,
            opcion_elegida=opcion_elegida,
            correcta=correcta,
            tiempo_respuesta=tiempo_respuesta
        )

        db.add(respuesta)
        db.commit()
        db.refresh(respuesta)

        return respuesta

    def finalizar_sesion(
        self,
        db: Session,
        sesion_id: int
    ) -> dict:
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


# Instancia global
test_service = TestService()