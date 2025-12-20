"""Главный модуль FastAPI приложения."""
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from app.database import get_db
from app.routers import auth, users, books, rentals, analytics
from app.services.analytics import AnalyticsService

app = FastAPI(
    title="Библиотека книг",
    description="API для управления библиотекой с функционалом аренды книг",
    version="1.0.0"
)

# Подключение роутеров
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(books.router)
app.include_router(rentals.router)
app.include_router(analytics.router)

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Главная страница с дашбордом."""
    service = AnalyticsService(db)
    
    context = {
        "request": request,
        "popular_books": service.get_popular_books(5),
        "genre_stats": service.get_genre_statistics(),
        "popularity_chart": service.generate_popularity_chart(),
        "genre_chart": service.generate_genre_chart(),
        "monthly_chart": service.generate_monthly_chart(),
    }
    
    return templates.TemplateResponse("index.html", context)


@app.get("/health")
def health_check():
    """Проверка работоспособности сервиса."""
    return {"status": "healthy"}
