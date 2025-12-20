"""Роутер аналитики."""
from typing import Dict, Any, List
from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.analytics import AnalyticsService
from app.auth.dependencies import get_current_active_user

router = APIRouter(prefix="/analytics", tags=["Аналитика"])


@router.get("/popular-books")
def get_popular_books(
    limit: int = 10,
    db: Session = Depends(get_db),
    user = Depends(get_current_active_user)
) -> List[Dict[str, Any]]:
    """Получить популярные книги."""
    service = AnalyticsService(db)
    return service.get_popular_books(limit)


@router.get("/genres")
def get_genre_statistics(
    db: Session = Depends(get_db),
    user = Depends(get_current_active_user)
) -> List[Dict[str, Any]]:
    """Получить статистику по жанрам."""
    service = AnalyticsService(db)
    return service.get_genre_statistics()


@router.get("/monthly")
def get_monthly_rentals(
    db: Session = Depends(get_db),
    user = Depends(get_current_active_user)
) -> List[Dict[str, Any]]:
    """Получить статистику аренд по месяцам."""
    service = AnalyticsService(db)
    return service.get_monthly_rentals()


@router.get("/active-users")
def get_active_users(
    limit: int = 10,
    db: Session = Depends(get_db),
    user = Depends(get_current_active_user)
) -> List[Dict[str, Any]]:
    """Получить самых активных пользователей."""
    service = AnalyticsService(db)
    return service.get_active_users(limit)


@router.get("/charts/popularity", response_class=HTMLResponse)
def popularity_chart(db: Session = Depends(get_db)):
    """График популярности книг (HTML с base64 изображением)."""
    service = AnalyticsService(db)
    chart = service.generate_popularity_chart()
    return f'<img src="data:image/png;base64,{chart}" />'


@router.get("/charts/genres", response_class=HTMLResponse)
def genre_chart(db: Session = Depends(get_db)):
    """График по жанрам."""
    service = AnalyticsService(db)
    chart = service.generate_genre_chart()
    return f'<img src="data:image/png;base64,{chart}" />'


@router.get("/charts/monthly", response_class=HTMLResponse)
def monthly_chart(db: Session = Depends(get_db)):
    """График аренд по месяцам."""
    service = AnalyticsService(db)
    chart = service.generate_monthly_chart()
    return f'<img src="data:image/png;base64,{chart}" />'
