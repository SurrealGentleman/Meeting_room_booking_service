# Meeting Room Booking Service

REST API сервис для бронирования переговорных комнат в коворкинге.

Сотрудники могут смотреть доступность комнат на дату, создавать и отменять свои бронирования. Администраторы имеют те же возможности и дополнительно могут отменять любые бронирования, создавать пользователей и комнаты.

## Стек

- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x
- Alembic
- Poetry
- JWT
- Pytest
- Docker и docker-compose

## Роли

- `employee` — смотрит комнаты и доступность, создает свои брони, видит и отменяет только свои брони.
- `admin` — имеет возможности сотрудника, видит/отменяет любые брони, создает пользователей и комнаты.

Seed-пользователи:

| Логин | Пароль | Роль |
| --- | --- | --- |
| `admin` | `admin123` | `admin` |
| `employee1` | `employee123` | `employee` |
| `employee2` | `employee123` | `employee` |

## Переменные окружения

Создайте `.env` по примеру:

```bash
cp .env.example .env
```

Основные переменные:

```env
APP_NAME=Meeting Room Booking Service
APP_ENV=local
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/meeting_rooms
JWT_SECRET_KEY=change-me-to-a-secure-32-byte-secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Запуск через Docker Compose

```bash
docker compose up --build
```

Compose автоматически:

1. Запустит PostgreSQL.
2. Применит миграции.
3. Создаст seed-данные.
4. Запустит FastAPI на `http://localhost:8000`.

Документация API:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## Запуск через Docker

Если PostgreSQL уже доступен отдельно:

```bash
docker build -t meeting-room-booking-service .
docker run --env-file .env -p 8000:8000 meeting-room-booking-service
```

Перед запуском API на чистой БД:

```bash
docker run --env-file .env meeting-room-booking-service poetry run alembic upgrade head
docker run --env-file .env meeting-room-booking-service poetry run python -m app.db.seed
```

## Локальный запуск

```bash
poetry install
poetry run alembic upgrade head
poetry run python -m app.db.seed
poetry run uvicorn app.main:app --reload
```

Healthcheck:

```bash
curl http://localhost:8000/health
```

## Тесты

```bash
poetry run pytest
```

Тесты покрывают:

- JWT и пароли
- получение профиля
- проверки ролей
- список комнат
- доступность комнат на дату
- создание брони
- запрет двойного бронирования
- запрет доступа к чужим броням
- отмену чужой брони администратором
- освобождение слота после отмены

## API

Базовый префикс: `/api/v1`.

### Auth

- `POST /auth/token` — получить JWT.

### Users

- `GET /users/me` — текущий пользователь.
- `POST /users` — создать пользователя, только admin.

### Rooms

- `GET /rooms` — список активных комнат.
- `POST /rooms` — создать комнату, только admin.
- `GET /rooms/{room_id}` — комната со слотами.
- `GET /rooms/availability?date=YYYY-MM-DD` — доступность всех комнат на дату.

### Bookings

- `POST /bookings` — создать бронь.
- `GET /bookings/me` — мои брони.
- `GET /bookings` — список броней с фильтрами, только admin.
- `GET /bookings/{booking_id}` — получить бронь.
- `DELETE /bookings/{booking_id}` — отменить бронь.

## Примеры запросов

Получить токен:

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=employee1&password=employee123"
```

Сохранить токен:

```bash
TOKEN="<access_token>"
```

Посмотреть текущего пользователя:

```bash
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN"
```

Посмотреть комнаты:

```bash
curl http://localhost:8000/api/v1/rooms \
  -H "Authorization: Bearer $TOKEN"
```

Посмотреть доступность:

```bash
curl "http://localhost:8000/api/v1/rooms/availability?date=2026-06-20" \
  -H "Authorization: Bearer $TOKEN"
```

Создать бронь:

```bash
curl -X POST http://localhost:8000/api/v1/bookings \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"room_id":1,"time_slot_id":1,"booking_date":"2026-06-20"}'
```

Посмотреть свои брони:

```bash
curl http://localhost:8000/api/v1/bookings/me \
  -H "Authorization: Bearer $TOKEN"
```

Отменить бронь:

```bash
curl -X DELETE http://localhost:8000/api/v1/bookings/1 \
  -H "Authorization: Bearer $TOKEN"
```

Пример запрета доступа к чужой брони:

```bash
curl http://localhost:8000/api/v1/bookings/1 \
  -H "Authorization: Bearer <token_employee2>"
```

Ответ:

```json
{
  "detail": "Access to this booking is forbidden"
}
```

## Бизнес-правила

- Слот принадлежит конкретной комнате.
- Нельзя забронировать слот другой комнаты.
- Нельзя забронировать уже занятый активной бронью слот.
- Отмененная бронь не блокирует слот.
- Сотрудник видит и отменяет только свои брони.
- Администратор может отменять любые брони.
- Защита от двойного бронирования закреплена в PostgreSQL частичным уникальным индексом.
