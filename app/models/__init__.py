"""Экспорт всех моделей."""
from app.models.user import User
from app.models.book import Book
from app.models.rental import Rental

__all__ = ["User", "Book", "Rental"]
