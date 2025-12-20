"""Тесты для пользователей."""
import pytest


class TestUserRegistration:
    """Тесты регистрации пользователей."""
    
    def test_register_user_success(self, client):
        """Успешная регистрация пользователя."""
        response = client.post(
            "/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "securepassword",
                "full_name": "New User"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data
    
    def test_register_duplicate_email(self, client, test_user):
        """Регистрация с существующим email."""
        response = client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "password": "password",
                "full_name": "Another User"
            }
        )
        assert response.status_code == 400
        assert "уже зарегистрирован" in response.json()["detail"]
    
    def test_register_invalid_email(self, client):
        """Регистрация с невалидным email."""
        response = client.post(
            "/auth/register",
            json={
                "email": "invalid-email",
                "password": "password",
                "full_name": "User"
            }
        )
        assert response.status_code == 422


class TestUserAuthentication:
    """Тесты аутентификации."""
    
    def test_login_success(self, client, test_user):
        """Успешный вход."""
        response = client.post(
            "/auth/login",
            data={"username": "test@example.com", "password": "testpassword"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client, test_user):
        """Неверный пароль."""
        response = client.post(
            "/auth/login",
            data={"username": "test@example.com", "password": "wrongpassword"}
        )
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        """Несуществующий пользователь."""
        response = client.post(
            "/auth/login",
            data={"username": "nobody@example.com", "password": "password"}
        )
        assert response.status_code == 401


class TestUserProfile:
    """Тесты профиля пользователя."""
    
    def test_get_current_user(self, client, auth_headers, test_user):
        """Получение текущего пользователя."""
        response = client.get("/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["full_name"] == test_user.full_name
    
    def test_get_current_user_unauthorized(self, client):
        """Запрос без авторизации."""
        response = client.get("/users/me")
        assert response.status_code == 401
