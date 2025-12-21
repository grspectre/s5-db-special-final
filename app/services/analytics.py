"""Сервис аналитики по книгам."""
import io
import base64
from typing import Dict, Any, List
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Для работы без GUI
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Book, Rental, User


class AnalyticsService:
    """Сервис для аналитики библиотеки."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_popular_books(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Получить самые популярные книги по количеству аренд."""
        result = (
            self.db.query(
                Book.id,
                Book.title,
                Book.author,
                func.count(Rental.id).label('rental_count')
            )
            .outerjoin(Rental, Book.id == Rental.book_id)
            .group_by(Book.id)
            .order_by(func.count(Rental.id).desc())
            .limit(limit)
            .all()
        )
        
        return [
            {
                "id": r.id,
                "title": r.title,
                "author": r.author,
                "rental_count": r.rental_count
            }
            for r in result
        ]
    
    def get_genre_statistics(self) -> List[Dict[str, Any]]:
        """Получить статистику по жанрам."""
        result = (
            self.db.query(
                Book.genre,
                func.count(Book.id).label('book_count'),
                func.count(Rental.id).label('rental_count')
            )
            .outerjoin(Rental, Book.id == Rental.book_id)
            .filter(Book.genre.isnot(None))
            .group_by(Book.genre)
            .all()
        )
        
        return [
            {
                "genre": r.genre,
                "book_count": r.book_count,
                "rental_count": r.rental_count
            }
            for r in result
        ]
    
    def get_monthly_rentals(self) -> List[Dict[str, Any]]:
        """Получить статистику аренд по месяцам."""
        result = (
            self.db.query(
                func.date_trunc('month', Rental.rented_at).label('month'),
                func.count(Rental.id).label('count')
            )
            .group_by(func.date_trunc('month', Rental.rented_at))
            .order_by(func.date_trunc('month', Rental.rented_at))
            .all()
        )
        
        return [
            {"month": r.month.strftime('%Y-%m') if r.month else None, "count": r.count}
            for r in result
        ]
    
    def get_active_users(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Получить самых активных пользователей."""
        result = (
            self.db.query(
                User.id,
                User.full_name,
                User.email,
                func.count(Rental.id).label('rental_count')
            )
            .outerjoin(Rental, User.id == Rental.user_id)
            .group_by(User.id)
            .order_by(func.count(Rental.id).desc())
            .limit(limit)
            .all()
        )
        
        return [
            {
                "id": r.id,
                "full_name": r.full_name,
                "email": r.email,
                "rental_count": r.rental_count
            }
            for r in result
        ]
    
    def generate_popularity_chart(self) -> str:
        """Генерация графика популярности книг."""
        popular = self.get_popular_books(10)
        
        if not popular:
            return self._empty_chart("Нет данных")
        
        df = pd.DataFrame(popular)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(data=df, x='rental_count', y='title', palette='viridis', ax=ax, legend=False, hue='title')
        ax.set_xlabel('Количество аренд')
        ax.set_ylabel('Книга')
        ax.set_title('Топ-10 популярных книг')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_genre_chart(self) -> str:
        """Генерация диаграммы по жанрам."""
        genres = self.get_genre_statistics()
        
        if not genres:
            return self._empty_chart("Нет данных по жанрам")
        
        df = pd.DataFrame(genres)
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Круговая диаграмма по количеству книг
        axes[0].pie(df['book_count'], labels=df['genre'], autopct='%1.1f%%')
        axes[0].set_title('Распределение книг по жанрам')
        
        # Столбчатая диаграмма по арендам
        sns.barplot(data=df, x='genre', y='rental_count', palette='coolwarm', ax=axes[1], legend=False, hue='rental_count')
        axes[1].set_xlabel('Жанр')
        axes[1].set_ylabel('Количество аренд')
        axes[1].set_title('Популярность жанров')
        axes[1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def generate_monthly_chart(self) -> str:
        """Генерация графика аренд по месяцам."""
        monthly = self.get_monthly_rentals()
        
        if not monthly:
            return self._empty_chart("Нет данных по арендам")
        
        df = pd.DataFrame(monthly)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.lineplot(data=df, x='month', y='count', marker='o', ax=ax)
        ax.set_xlabel('Месяц')
        ax.set_ylabel('Количество аренд')
        ax.set_title('Динамика аренд по месяцам')
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig) -> str:
        """Конвертация matplotlib figure в base64."""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        return base64.b64encode(buf.getvalue()).decode('utf-8')
    
    def _empty_chart(self, message: str) -> str:
        """Создание пустого графика с сообщением."""
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, message, ha='center', va='center', fontsize=14)
        ax.axis('off')
        return self._fig_to_base64(fig)
