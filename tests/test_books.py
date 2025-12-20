"""Тесты для книг."""
import pytest


@pytest.fixture
def test_book(db):
    """Создание тестовой книги."""
    from app.models import Book
    book = Book(
        title="Test Book",
        author="Test Author",
        isbn="1234567890",
        year=2023,
        genre="Fiction",
        quantity=3,
        available=3
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


class TestBookCRUD:
    """Тесты CRUD операций с книгами."""
    
    def test_create_book(self, client, admin_headers):
        """Создание книги (админ)."""
        response = client.post(
            "/books/",
            json={
                "title": "New Book",
                "author": "New Author",
                "isbn": "0987654321",
                "year": 2024,
                "genre": "Science",
                "quantity": 5
            },
            headers=admin_headers
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Book"
        assert data["available"] == 5
    
    def test_create_book_unauthorized(self, client, auth_headers):
        """Создание книги обычным пользователем (запрещено)."""
        response = client.post(
            "/books/",
            json={
                "title": "Book",
                "author": "Author",
                "quantity": 1
            },
            headers=auth_headers
        )
        assert response.status_code == 403
    
    def test_get_books(self, client, test_book):
        """Получение списка книг."""
        response = client.get("/books/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(b["title"] == "Test Book" for b in data)
    
    def test_get_book_by_id(self, client, test_book):
        """Получение книги по ID."""
        response = client.get(f"/books/{test_book.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == test_book.title
    
    def test_get_nonexistent_book(self, client):
        """Получение несуществующей книги."""
        response = client.get("/books/99999")
        assert response.status_code == 404
    
    def test_update_book(self, client, admin_headers, test_book):
        """Обновление книги."""
        response = client.put(
            f"/books/{test_book.id}",
            json={"title": "Updated Title"},
            headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
    
    def test_delete_book(self, client, admin_headers, test_book):
        """Удаление книги."""
        response = client.delete(
            f"/books/{test_book.id}",
            headers=admin_headers
        )
        assert response.status_code == 204


class TestBookSearch:
    """Тесты поиска и фильтрации книг."""
    
    def test_filter_by_title(self, client, test_book):
        """Фильтрация по названию."""
        response = client.get("/books/?title=Test")
        assert response.status_code == 200
        data = response.json()
        assert all("Test" in b["title"] for b in data)
    
    def test_filter_by_genre(self, client, test_book):
        """Фильтрация по жанру."""
        response = client.get("/books/?genre=Fiction")
        assert response.status_code == 200
        data = response.json()
        assert all(b["genre"] == "Fiction" for b in data)
    
    def test_search_books(self, client, test_book):
        """Поиск книг."""
        response = client.get("/books/search?q=Test")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
