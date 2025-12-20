"""Тесты для аренды книг."""
import pytest
from datetime import datetime, timedelta


@pytest.fixture
def test_book_for_rental(db):
    """Книга для тестирования аренды."""
    from app.models import Book
    book = Book(
        title="Rental Test Book",
        author="Author",
        quantity=2,
        available=2
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


class TestRentals:
    """Тесты аренды книг."""
    
    def test_create_rental(self, client, auth_headers, test_book_for_rental, db):
        """Создание аренды."""
        response = client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id, "rental_days": 7},
            headers=auth_headers
        )
        assert response.status_code == 201
        data = response.json()
        assert data["book_id"] == test_book_for_rental.id
        assert data["returned_at"] is None
        
        # Проверка уменьшения доступности
        db.refresh(test_book_for_rental)
        assert test_book_for_rental.available == 1
    
    def test_create_rental_unavailable_book(self, client, auth_headers, test_book_for_rental, db):
        """Попытка арендовать недоступную книгу."""
        test_book_for_rental.available = 0
        db.commit()
        
        response = client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id},
            headers=auth_headers
        )
        assert response.status_code == 400
        assert "недоступна" in response.json()["detail"]
    
    def test_return_book(self, client, auth_headers, test_book_for_rental, db):
        """Возврат книги."""
        # Создаём аренду
        response = client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id},
            headers=auth_headers
        )
        rental_id = response.json()["id"]
        
        # Возвращаем
        response = client.post(
            f"/rentals/{rental_id}/return",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["returned_at"] is not None
        
        # Проверка увеличения доступности
        db.refresh(test_book_for_rental)
        assert test_book_for_rental.available == 2
    
    def test_get_my_rentals(self, client, auth_headers, test_book_for_rental):
        """Получение своих аренд."""
        # Создаём аренду
        client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id},
            headers=auth_headers
        )
        
        response = client.get("/rentals/my", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
    
    def test_cannot_rent_same_book_twice(self, client, auth_headers, test_book_for_rental):
        """Нельзя взять одну книгу дважды."""
        # Первая аренда
        client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id},
            headers=auth_headers
        )
        
        # Попытка второй аренды
        response = client.post(
            "/rentals/",
            json={"book_id": test_book_for_rental.id},
            headers=auth_headers
        )
        assert response.status_code == 400
        assert "уже арендовали" in response.json()["detail"]
