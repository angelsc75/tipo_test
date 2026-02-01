from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReporteCreate(BaseModel):
    pregunta_id: int
    comentario: Optional[str] = None


class ReporteResponse(BaseModel):
    id: int
    pregunta_id: int
    usuario_id: int
    comentario: Optional[str]
    estado: str
    created_at: datetime

    class Config:
        from_attributes = True