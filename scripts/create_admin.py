"""Скрипт создания администратора."""
import sys
sys.path.insert(0, '.')

from app.database import SessionLocal
from app.models import User
from app.auth.security import get_password_hash


def create_admin(email: str, password: str, full_name: str):
    """Создать пользователя-администратора."""
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"Пользователь {email} уже существует")
            return
        
        admin = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            is_admin=True
        )
        db.add(admin)
        db.commit()
        print(f"Администратор {email} создан успешно!")
    finally:
        db.close()


if __name__ == "__main__":
    create_admin(
        email="admin@library.com",
        password="admin123",
        full_name="Администратор"
    )
