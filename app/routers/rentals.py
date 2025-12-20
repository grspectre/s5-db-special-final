"""Роутер аренды книг."""
from typing import List
from datetime import datetime, timedelta, UTC
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Book, Rental
from app.schemas import RentalCreate, RentalResponse
from app.auth.dependencies import get_current_active_user, get_admin_user

router = APIRouter(prefix="/rentals", tags=["Аренда"])


@router.post("/", response_model=RentalResponse, status_code=status.HTTP_201_CREATED)
def create_rental(
    rental_data: RentalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Взять книгу в аренду."""
    book = db.query(Book).filter(Book.id == rental_data.book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена"
        )
    
    if book.available <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Книга недоступна для аренды"
        )
    
    # Проверка: не взял ли пользователь эту книгу ранее
    existing_rental = db.query(Rental).filter(
        Rental.user_id == current_user.id,
        Rental.book_id == book.id,
        Rental.returned_at.is_(None)
    ).first()
    
    if existing_rental:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже арендовали эту книгу"
        )
    
    # Создание аренды
    rental = Rental(
        user_id=current_user.id,
        book_id=book.id,
        due_date=datetime.now(UTC) + timedelta(days=rental_data.rental_days)
    )
    
    # Уменьшение доступного количества
    book.available -= 1
    
    db.add(rental)
    db.commit()
    db.refresh(rental)
    
    return RentalResponse(
        id=rental.id,
        user_id=rental.user_id,
        book_id=rental.book_id,
        rented_at=rental.rented_at,
        due_date=rental.due_date,
        returned_at=rental.returned_at,
        book_title=book.title,
        user_name=current_user.full_name
    )


@router.post("/{rental_id}/return", response_model=RentalResponse)
def return_book(
    rental_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Вернуть книгу."""
    rental = db.query(Rental).filter(Rental.id == rental_id).first()
    if not rental:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Аренда не найдена"
        )
    
    # Проверка прав
    if rental.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав"
        )
    
    if rental.returned_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Книга уже возвращена"
        )
    
    rental.returned_at = datetime.now(UTC)
    rental.book.available += 1
    
    db.commit()
    db.refresh(rental)
    
    return RentalResponse(
        id=rental.id,
        user_id=rental.user_id,
        book_id=rental.book_id,
        rented_at=rental.rented_at,
        due_date=rental.due_date,
        returned_at=rental.returned_at,
        book_title=rental.book.title,
        user_name=rental.user.full_name
    )


@router.get("/my", response_model=List[RentalResponse])
def get_my_rentals(
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить мои аренды."""
    query = db.query(Rental).filter(Rental.user_id == current_user.id)
    
    if active_only:
        query = query.filter(Rental.returned_at.is_(None))
    
    rentals = query.all()
    
    return [
        RentalResponse(
            id=r.id,
            user_id=r.user_id,
            book_id=r.book_id,
            rented_at=r.rented_at,
            due_date=r.due_date,
            returned_at=r.returned_at,
            book_title=r.book.title,
            user_name=r.user.full_name
        )
        for r in rentals
    ]


@router.get("/", response_model=List[RentalResponse])
def get_all_rentals(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """Получить все аренды (только админ)."""
    rentals = db.query(Rental).offset(skip).limit(limit).all()
    
    return [
        RentalResponse(
            id=r.id,
            user_id=r.user_id,
            book_id=r.book_id,
            rented_at=r.rented_at,
            due_date=r.due_date,
            returned_at=r.returned_at,
            book_title=r.book.title,
            user_name=r.user.full_name
        )
        for r in rentals
    ]
