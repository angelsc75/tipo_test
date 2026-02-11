from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class OpcionSchema(BaseModel):
    texto: str
    correcta: bool


class PreguntaContenido(BaseModel):
    enunciado: str
    opciones: List[OpcionSchema]
    explicacion: Optional[str] = None
    dificultad: Optional[str] = None
    concepto_clave: Optional[str] = None


class PreguntaBase(BaseModel):
    contenido: PreguntaContenido
    activa: bool = True


class PreguntaCreate(PreguntaBase):
    tema_id: int


class PreguntaResponse(PreguntaBase):
    id: int
    tema_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)