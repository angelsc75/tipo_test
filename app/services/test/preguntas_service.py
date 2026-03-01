"""Servicio para obtención de preguntas."""

import random
from typing import List
from sqlalchemy.orm import Session

from app.models.pregunta import Pregunta
from app.models.respuesta import Respuesta
from app.models.tema import Temario, Bloque, Tema


class PreguntasService:
    """Servicio para obtener preguntas de tests."""
    
    def obtener_por_tema(
        self,
        db: Session,
        tema_id: int,
        num_preguntas: int = 10,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas aleatorias de un tema evitando repeticiones recientes."""
        
        preguntas_recientes = self._obtener_preguntas_recientes(db, usuario_id)
        
        # Intentar obtener preguntas no recientes
        query = db.query(Pregunta).filter(
            Pregunta.tema_id == tema_id,
            Pregunta.activa == True
        )
        
        if preguntas_recientes:
            query = query.filter(~Pregunta.id.in_(preguntas_recientes))
        
        preguntas = query.all()
        
        # Si no hay suficientes, incluir todas
        if len(preguntas) < num_preguntas:
            preguntas = db.query(Pregunta).filter(
                Pregunta.tema_id == tema_id,
                Pregunta.activa == True
            ).all()
        
        # Seleccionar aleatoriamente
        if len(preguntas) >= num_preguntas:
            return random.sample(preguntas, num_preguntas)
        return preguntas
    
    def obtener_por_bloque(
        self,
        db: Session,
        bloque_id: int,
        num_preguntas: int = 10,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas aleatorias de un bloque."""
        
        # Obtener temas del bloque
        temas = db.query(Tema).filter(Tema.bloque_id == bloque_id).all()
        temas_ids = [t.id for t in temas]
        
        if not temas_ids:
            return []
        
        preguntas_recientes = self._obtener_preguntas_recientes(db, usuario_id)
        
        # Intentar obtener preguntas no recientes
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
        
        # Seleccionar aleatoriamente
        if len(preguntas) >= num_preguntas:
            return random.sample(preguntas, num_preguntas)
        return preguntas
    
    def obtener_por_temario(
        self,
        db: Session,
        temario_id: int,
        usuario_id: int = None
    ) -> List[Pregunta]:
        """Obtiene preguntas para un simulacro según config_examen del temario."""
        
        temario = db.query(Temario).filter(Temario.id == temario_id).first()
        
        if not temario or not temario.config_examen:
            raise ValueError("Temario no encontrado o sin configuración de examen")
        
        config = temario.config_examen
        distribucion = config.get("distribucion", [])
        
        preguntas_recientes = self._obtener_preguntas_recientes(db, usuario_id, limite=200)
        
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
        # Ya vienen mezcladas por bloque. se mantiene orden por bloques
        # random.shuffle(todas_preguntas)
        
        return todas_preguntas
    
    def _obtener_preguntas_recientes(
        self,
        db: Session,
        usuario_id: int,
        limite: int = 50
    ) -> List[int]:
        """Obtiene IDs de preguntas respondidas recientemente por el usuario."""
        if not usuario_id:
            return []
        
        respuestas_recientes = db.query(Respuesta).filter(
            Respuesta.usuario_id == usuario_id
        ).order_by(Respuesta.id.desc()).limit(limite).all()
        
        return [r.pregunta_id for r in respuestas_recientes]