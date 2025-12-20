"""Экспорт всех моделей."""
from .user import User
from .book import Book
from .rental import Rental

__all__ = ["User", "Book", "Rental"]
