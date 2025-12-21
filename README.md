# 📚 Библиотека книг

REST API сервис для управления библиотекой с функционалом аренды книг.

## Видео-демонстрация

[Ссылка на демонстрацию на Яндекс.Диске](https://disk.360.yandex.ru/i/BLw3kDFDLKZnBQ)

## ERD диаграмма

![erd diagram](documentation/erd.png)

## 🛠 Технологии

- **Backend:** FastAPI
- **База данных:** PostgreSQL
- **ORM:** SQLAlchemy 2.0
- **Миграции:** Alembic
- **Аутентификация:** JWT (python-jose)
- **Аналитика:** pandas, matplotlib, seaborn
- **Тесты:** pytest
- **Контейнеризация:** Docker, docker-compose

## 🚀 Быстрый старт

### Через Docker (рекомендуется)

```bash
# Клонировать репозиторий
git clone https://github.com/username/library-service.git
cd library-service

# Запустить
docker-compose up --build

# Приложение доступно на http://localhost:8000

Локально
# Установить зависимости
pip install -r requirements.txt

# Поднять PostgreSQL
docker-compose up -d db

# Применить миграции
alembic upgrade head

# Запустить приложение
uvicorn app.main:app --reload

📖 API Документация

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc
Дашборд: http://localhost:8000/

🔐 Аутентификация

Зарегистрировать пользователя: POST /auth/register
Получить токен: POST /auth/login
Использовать токен в заголовке: Authorization: Bearer <token>

📊 API Endpoints
Аутентификация

POST /auth/register - Регистрация
POST /auth/login - Авторизация

Пользователи

GET /users/me - Текущий пользователь
GET /users/ - Список пользователей (админ)
PUT /users/{id} - Обновить пользователя
DELETE /users/{id} - Удалить (админ)

Книги

POST /books/ - Создать книгу (админ)
GET /books/ - Список с фильтрацией
GET /books/search?q= - Поиск
GET /books/{id} - Получить книгу
PUT /books/{id} - Обновить (админ)
DELETE /books/{id} - Удалить (админ)

Аренда

POST /rentals/ - Взять книгу
POST /rentals/{id}/return - Вернуть книгу
GET /rentals/my - Мои аренды
GET /rentals/ - Все аренды (админ)

Аналитика

GET /analytics/popular-books - Популярные книги
GET /analytics/genres - Статистика по жанрам
GET /analytics/monthly - По месяцам
GET /analytics/charts/* - Графики

🧪 Тестирование
# Запуск всех тестов
pytest

# С покрытием
pytest --cov=app --cov-report=html

# Конкретный файл
pytest tests/test_books.py -v

# 📁 Структура проекта
library_service/
├── app/
│   ├── main.py          # Точка входа
│   ├── config.py        # Конфигурация
│   ├── database.py      # Подключение к БД
│   ├── models/          # SQLAlchemy модели
│   ├── schemas/         # Pydantic схемы
│   ├── routers/         # API эндпоинты
│   ├── services/        # Бизнес-логика
│   ├── auth/            # Аутентификация
│   └── templates/       # HTML шаблоны
├── alembic/             # Миграции
├── tests/               # Тесты
├── docker-compose.yml
├── Dockerfile
└── requirements.txt

# 🔒 Безопасность

Пароли хешируются (bcrypt)
JWT токены с ограниченным временем жизни
Защита от SQL-инъекций (SQLAlchemy ORM)
Валидация входных данных (Pydantic)
Разграничение прав (user/admin)
```

### 👤 Автор
Антон Шанаурин - stud0000298878@utmn.ru

### Пользователи для теста

```
user1@library.com:user123 - обычный пользователь
admin@library.com:admin123 - Администратор
```