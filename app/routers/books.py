"""Роутер книг."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from app.database import get_db
from app.models import Book
from app.schemas import BookCreate, BookUpdate, BookResponse
from app.auth.dependencies import get_admin_user

router = APIRouter(prefix="/books", tags=["Книги"])


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    book_data: BookCreate,
    db: Session = Depends(get_db),
    admin = Depends(get_admin_user)
):
    """Создать новую книгу (только админ)."""
    # Проверка уникальности ISBN
    if book_data.isbn:
        existing = db.query(Book).filter(Book.isbn == book_data.isbn).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Книга с таким ISBN уже существует"
            )
    
    book = Book(**book_data.model_dump(), available=book_data.quantity)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.get("/", response_model=List[BookResponse])
def get_books(
    skip: int = 0,
    limit: int = 100,
    title: Optional[str] = Query(None, description="Поиск по названию"),
    author: Optional[str] = Query(None, description="Поиск по автору"),
    genre: Optional[str] = Query(None, description="Фильтр по жанру"),
    year_from: Optional[int] = Query(None, description="Год издания от"),
    year_to: Optional[int] = Query(None, description="Год издания до"),
    available_only: bool = Query(False, description="Только доступные"),
    db: Session = Depends(get_db)
):
    """Получить список книг с фильтрацией."""
    query = db.query(Book).filter(Book.deleted_at.is_(None))
    
    # Применение фильтров
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if genre:
        query = query.filter(Book.genre.ilike(f"%{genre}%"))
    if year_from:
        query = query.filter(Book.year >= year_from)
    if year_to:
        query = query.filter(Book.year <= year_to)
    if available_only:
        query = query.filter(Book.available > 0)
    
    return query.offset(skip).limit(limit).all()


@router.get("/search", response_model=List[BookResponse])
def search_books(
    q: str = Query(..., min_length=2, description="Поисковый запрос"),
    db: Session = Depends(get_db)
):
    """Поиск книг по названию, автору или ISBN."""
    search_term = f"%{q}%"
    return db.query(Book).filter(
        Book.deleted_at.is_(None),
        or_(
            Book.title.ilike(search_term),
            Book.author.ilike(search_term),
            Book.isbn.ilike(search_term)
        )
    ).all()


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Получить книгу по ID."""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена"
        )
    return book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: Session = Depends(get_db),
    admin = Depends(get_admin_user)
):
    """Обновить книгу (только админ)."""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена"
        )
    
    update_data = book_data.model_dump(exclude_unset=True)
    
    # Обновление available при изменении quantity
    if "quantity" in update_data:
        diff = update_data["quantity"] - book.quantity
        book.available = max(0, book.available + diff)
    
    for field, value in update_data.items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    admin = Depends(get_admin_user)
):
    """Удалить книгу (только админ)."""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена"
        )
    
    book.deleted_at = func.now()
    db.commit()
