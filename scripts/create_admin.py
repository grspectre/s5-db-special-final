"""Скрипт сидирования: админ + тестовые данные (книги/пользователи/аренды)."""

import sys

sys.path.insert(0, ".")

from datetime import datetime, timedelta, timezone
import random

from sqlalchemy import select, func

from app.database import SessionLocal
from app.models import User, Book, Rental
from app.auth.security import get_password_hash


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def get_or_create_admin(db, email: str, password: str, full_name: str) -> User:
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        print(f"[seed] Админ {email} уже существует")
        return existing

    admin = User(
        email=email,
        hashed_password=get_password_hash(password),
        full_name=full_name,
        is_admin=True,
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    print(f"[seed] Администратор {email} создан успешно!")
    return admin


def seed_users(db, users_data: list[tuple[str, str, str]]) -> list[User]:
    """Создаёт обычных пользователей, если их нет (по email)."""
    created_or_existing: list[User] = []
    for email, password, full_name in users_data:
        user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if user:
            created_or_existing.append(user)
            continue
        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            is_admin=False,
            is_active=True,
        )
        db.add(user)
        created_or_existing.append(user)

    db.commit()
    # refresh, чтобы точно были id
    for u in created_or_existing:
        db.refresh(u)
    print(f"[seed] Пользователи: {len(created_or_existing)} (созданы или найдены)")
    return created_or_existing


def seed_books(db, books_data: list[dict]) -> list[Book]:
    """Создаёт книги, если их нет (по isbn; если isbn=None — по title+author)."""
    created_or_existing: list[Book] = []

    for data in books_data:
        isbn = data.get("isbn")
        if isbn:
            book = db.execute(
                select(Book).where(Book.isbn == isbn)
            ).scalar_one_or_none()
        else:
            book = db.execute(
                select(Book).where(
                    Book.title == data["title"], Book.author == data["author"]
                )
            ).scalar_one_or_none()

        if book:
            created_or_existing.append(book)
            continue

        book = Book(**data)
        # Нормализуем available под quantity
        if book.available is None:
            book.available = book.quantity
        else:
            book.available = min(book.available, book.quantity)

        db.add(book)
        created_or_existing.append(book)

    db.commit()
    for b in created_or_existing:
        db.refresh(b)
    print(f"[seed] Книги: {len(created_or_existing)} (созданы или найдены)")
    return created_or_existing


def seed_rentals(
    db, users: list[User], books: list[Book], rentals_count: int = 18
) -> int:
    """
    Создаёт аренды и обновляет available у книг.
    Часть аренд — возвращённые, часть — активные (returned_at=None).
    """
    random.seed(42)

    # Чтобы не уйти в минус по available и не дублировать совсем уж бессмысленно:
    # будем подбирать только книги с available > 0 для новых активных аренд.
    created = 0
    now = _utcnow()

    # Создадим немного "истории": больше аренд, чем активных
    for i in range(rentals_count):
        user = random.choice(users)

        # 60% сделаем как возвращённые (не влияют на текущую available),
        # 40% — активные (уменьшают available).
        returned = random.random() < 0.6

        if returned:
            # Можно брать любую книгу, даже если сейчас available=0 (историческая аренда).
            book = random.choice(books)

            rented_at = now - timedelta(days=random.randint(10, 120))
            due_date = rented_at + timedelta(days=14)
            returned_at = rented_at + timedelta(days=random.randint(1, 20))

            rental = Rental(
                user_id=user.id,
                book_id=book.id,
                rented_at=rented_at,
                due_date=due_date,
                returned_at=returned_at,
            )
            db.add(rental)
            created += 1
        else:
            # Активная аренда требует available > 0
            candidates = [b for b in books if (b.available or 0) > 0]
            if not candidates:
                # Нечего выдавать — выходим раньше
                break
            book = random.choice(candidates)

            rented_at = now - timedelta(days=random.randint(0, 7))
            due_date = rented_at + timedelta(days=14)

            rental = Rental(
                user_id=user.id,
                book_id=book.id,
                rented_at=rented_at,
                due_date=due_date,
                returned_at=None,
            )
            db.add(rental)

            # уменьшаем available
            book.available = (book.available or 0) - 1
            created += 1

    db.commit()
    print(f"[seed] Аренды: создано {created}")
    return created


def print_stats(db) -> None:
    """Небольшая статистика по данным."""
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    total_books = db.scalar(select(func.count()).select_from(Book)) or 0
    total_rentals = db.scalar(select(func.count()).select_from(Rental)) or 0

    active_rentals = (
        db.scalar(
            select(func.count()).select_from(Rental).where(Rental.returned_at.is_(None))
        )
        or 0
    )
    returned_rentals = total_rentals - active_rentals

    print("[seed] ---- STATS ----")
    print(f"[seed] users: {total_users}")
    print(f"[seed] books: {total_books}")
    print(
        f"[seed] rentals: {total_rentals} (active={active_rentals}, returned={returned_rentals})"
    )


def seed_all():
    db = SessionLocal()
    try:
        # 1) Админ
        get_or_create_admin(
            db=db,
            email="admin@library.com",
            password="admin123",
            full_name="Администратор",
        )

        # 2) Обычные пользователи
        users = seed_users(
            db,
            [
                ("user1@library.com", "user123", "Пользователь 1"),
                ("user2@library.com", "user123", "Пользователь 2"),
                ("user3@library.com", "user123", "Пользователь 3"),
                ("user4@library.com", "user123", "Пользователь 4"),
                ("user5@library.com", "user123", "Пользователь 5"),
            ],
        )

        # 3) Книги (10 шт)
        books = seed_books(
            db,
            [
                dict(
                    title="Clean Code",
                    author="Robert C. Martin",
                    isbn="9780132350884",
                    year=2008,
                    genre="Programming",
                    quantity=3,
                    available=3,
                ),
                dict(
                    title="The Pragmatic Programmer",
                    author="Andrew Hunt",
                    isbn="9780201616224",
                    year=1999,
                    genre="Programming",
                    quantity=2,
                    available=2,
                ),
                dict(
                    title="Design Patterns",
                    author="Erich Gamma",
                    isbn="9780201633610",
                    year=1994,
                    genre="Programming",
                    quantity=2,
                    available=2,
                ),
                dict(
                    title="Introduction to Algorithms",
                    author="Cormen et al.",
                    isbn="9780262046305",
                    year=2022,
                    genre="Algorithms",
                    quantity=1,
                    available=1,
                ),
                dict(
                    title="Python Crash Course",
                    author="Eric Matthes",
                    isbn="9781593279288",
                    year=2019,
                    genre="Python",
                    quantity=4,
                    available=4,
                ),
                dict(
                    title="Fluent Python",
                    author="Luciano Ramalho",
                    isbn="9781492056355",
                    year=2022,
                    genre="Python",
                    quantity=2,
                    available=2,
                ),
                dict(
                    title="Effective Java",
                    author="Joshua Bloch",
                    isbn="9780134685991",
                    year=2018,
                    genre="Java",
                    quantity=2,
                    available=2,
                ),
                dict(
                    title="Refactoring",
                    author="Martin Fowler",
                    isbn="9780134757599",
                    year=2018,
                    genre="Programming",
                    quantity=1,
                    available=1,
                ),
                dict(
                    title="SQL Antipatterns",
                    author="Bill Karwin",
                    isbn="9781934356555",
                    year=2010,
                    genre="Databases",
                    quantity=2,
                    available=2,
                ),
                dict(
                    title="Grokking Algorithms",
                    author="Aditya Bhargava",
                    isbn="9781617292231",
                    year=2016,
                    genre="Algorithms",
                    quantity=3,
                    available=3,
                ),
            ],
        )

        # 4) Rentals + “статистика”
        seed_rentals(db, users=users, books=books, rentals_count=18)
        print_stats(db)

    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
