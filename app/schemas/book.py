"""Схемы книги для валидации."""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class BookBase(BaseModel):
    """Базовая схема книги."""
    title: str
    author: str
    isbn: Optional[str] = None
    year: Optional[int] = None
    genre: Optional[str] = None
    quantity: int = 1


class BookCreate(BookBase):
    """Схема создания книги."""
    pass


class BookUpdate(BaseModel):
    """Схема обновления книги."""
    title: Optional[str] = None
    author: Optional[str] = None
    isbn: Optional[str] = None
    year: Optional[int] = None
    genre: Optional[str] = None
    quantity: Optional[int] = None


class BookResponse(BookBase):
    """Схема ответа с данными книги."""
    id: int
    available: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class BookFilter(BaseModel):
    """Фильтры для поиска книг."""
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    available_only: bool = False
