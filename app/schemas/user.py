"""Схемы пользователя для валидации."""
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    """Базовая схема пользователя."""
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    """Схема создания пользователя."""
    password: str


class UserUpdate(BaseModel):
    """Схема обновления пользователя."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Схема ответа с данными пользователя."""
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Схема JWT токена."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Данные из токена."""
    email: Optional[str] = None
