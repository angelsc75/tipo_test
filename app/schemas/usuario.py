from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


class UsuarioCreate(BaseModel):
    email: EmailStr
    nombre: str
    password: str
    temario_id: Optional[int] = None


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class UsuarioResponse(BaseModel):
    id: int
    email: str
    nombre: str
    temario_id: Optional[int] = None
    temario_nombre: Optional[str] = None
    is_admin: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)