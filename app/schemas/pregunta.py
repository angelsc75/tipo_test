from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

class OpcionSchema(BaseModel):
    texto: str
    correcta: bool
    
class OpcionCreate(BaseModel):
    texto: str
    correcta: bool


class PreguntaBase(BaseModel):
    tema_id: int
    contenido: dict
    estado: Optional[str] = "pendiente"
    activa: Optional[bool] = False


class PreguntaCreate(BaseModel):
    tema_id: int
    enunciado: str
    opciones: List[OpcionCreate]
    explicacion: Optional[str] = None


class PreguntaUpdate(BaseModel):
    contenido: Optional[dict] = None
    estado: Optional[str] = None
    activa: Optional[bool] = None


class PreguntaResponse(PreguntaBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PreguntaContenido(BaseModel):
    enunciado: str
    opciones: List[OpcionSchema]
    explicacion: Optional[str] = None
    dificultad: Optional[str] = None
    concepto_clave: Optional[str] = None