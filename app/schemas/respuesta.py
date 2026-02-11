from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class RespuestaBase(BaseModel):
    pregunta_id: int
    opcion_elegida: int
    tiempo_respuesta: Optional[float] = None


class RespuestaCreate(RespuestaBase):
    pass


class RespuestaResponse(RespuestaBase):
    id: int
    usuario_id: int
    sesion_id: int
    correcta: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConfigTest(BaseModel):
    num_preguntas: int = 10
    num_opciones: int = 4


class SesionTestCreate(BaseModel):
    bloque_id: Optional[int] = None
    tema_id: Optional[int] = None
    config: ConfigTest


class SesionTestResponse(BaseModel):
    id: int
    usuario_id: int
    bloque_id: Optional[int]
    tema_id: Optional[int]
    config: ConfigTest
    puntuacion: Optional[float]
    completado: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResultadoTest(BaseModel):
    sesion_id: int
    total_preguntas: int
    correctas: int
    puntuacion: float
    tiempo_total: Optional[float] = None