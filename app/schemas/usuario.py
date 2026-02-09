from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UsuarioCreate(BaseModel):
    email: EmailStr
    nombre: str
    password: str
    temario_id: int


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class UsuarioResponse(BaseModel):
    id: int
    email: str
    nombre: str
    temario_id: Optional[int]
    temario_nombre: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True