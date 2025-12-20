"""Схемы аренды для валидации."""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class RentalCreate(BaseModel):
    """Схема создания аренды."""
    book_id: int
    rental_days: int = 14  # По умолчанию 2 недели


class RentalResponse(BaseModel):
    """Схема ответа с данными аренды."""
    id: int
    user_id: int
    book_id: int
    rented_at: datetime
    due_date: datetime
    returned_at: Optional[datetime] = None
    book_title: Optional[str] = None
    user_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)