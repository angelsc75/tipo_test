from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class TemarioBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class TemarioCreate(TemarioBase):
    pass


class TemarioResponse(TemarioBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BloqueBase(BaseModel):
    numero: int
    nombre: str
    descripcion: Optional[str] = None
    orden: Optional[int] = None


class BloqueCreate(BloqueBase):
    temario_id: int


class BloqueResponse(BloqueBase):
    id: int
    temario_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TemaBase(BaseModel):
    numero: int
    titulo: str
    conceptos_clave: Optional[List[str]] = None
    orden: Optional[int] = None


class TemaCreate(TemaBase):
    bloque_id: int


class TemaResponse(TemaBase):
    id: int
    bloque_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TemaUpdate(BaseModel):
    numero: Optional[int] = None
    titulo: Optional[str] = None
    conceptos_clave: Optional[List[str]] = None