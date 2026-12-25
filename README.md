# Budget Tracker API (Платформа учёта расходов и бюджетов)

Backend-сервис (REST API) для управления личными счетами, категориями доходов и расходов, фиксации транзакций и контроля месячных бюджетных лимитов.

## Стек технологий
* **Язык:** Python 3
* **Фреймворк:** FastAPI
* **БД и ORM:** SQLite + SQLAlchemy
* **Валидация и тесты:** Pydantic v2 + Pytest

## Архитектура проекта
Проект разделён на логические слои:
* `app/routers.py` — REST-эндпоинты (контроллеры)
* `app/services.py` — бизнес-логика, пересчёт баланса и контроль лимитов
* `app/repositories.py` — слой доступа к данным (SQLAlchemy запросы)
* `app/models.py` — ORM-модели таблиц БД (`users`, `accounts`, `categories`, `transactions`, `budgets`)
* `app/schemas.py` — DTO и схемы валидации входных/выходных данных
* `static/index.html` — веб-интерфейс для демонстрации работы API
* `tests/test_budget.py` — модульные и интеграционные тесты

## Схема базы данных (ER-диаграмма)

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : "владеет"
    USERS ||--o{ CATEGORIES : "создаёт"
    ACCOUNTS ||--o{ TRANSACTIONS : "содержит"
    CATEGORIES ||--o{ TRANSACTIONS : "классифицирует"
    CATEGORIES ||--o{ BUDGETS : "ограничивает"

    USERS {
        int id PK
        string name
        string email
        datetime created_at
    }
    ACCOUNTS {
        int id PK
        int user_id FK
        string name
        float balance
    }
    CATEGORIES {
        int id PK
        int user_id FK
        string name
        string type
    }
    TRANSACTIONS {
        int id PK
        int account_id FK
        int category_id FK
        float amount
        string type
        string description
        datetime created_at
    }
    BUDGETS {
        int id PK
        int category_id FK
        string month
        float limit_amount
    }
```

## Инструкция по запуску
1. Клонировать репозиторий и перейти в папку проекта:
   ```bash
   git clone https://github.com
   cd practice-budget-api
   ```
2. Создать и активировать виртуальное окружение:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Скопировать файл конфигурации:
   ```bash
   copy .env.example .env
   ```
5. Запустить сервер:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
6. Открыть в браузере:
   * Интерактивная документация Swagger UI: `http://127.0.0`
   * Веб-интерфейс демонстрации: `http://127.0.0`

## Примеры API-запросов

**1. Создание пользователя (`POST /users`)**
```json
{
  "name": "Иван Петушков",
  "email": "ivan@example.com"
}
```

**2. Создание счёта (`POST /accounts`)**
```json
{
  "user_id": 1,
  "name": "Основная карта",
  "balance": 15000.0
}
```

**3. Установка месячного лимита (`POST /budgets`)**
```json
{
  "category_id": 1,
  "month": "2026-12",
  "limit_amount": 5000.0
}
```

**4. Проведение расхода (`POST /transactions`)**
```json
{
  "account_id": 1,
  "category_id": 1,
  "amount": 6000.0,
  "type": "expense",
  "description": "Покупка продуктов"
}
```

**5. Получение сводной аналитики за месяц (`GET /analytics/summary?user_id=1&month=2026-12`)**
```json
{
  "user_id": 1,
  "month": "2026-12",
  "total_income": 0.0,
  "total_expense": 6000.0,
  "net_balance_change": -6000.0,
  "budgets_status": [
    {
      "category_id": 1,
      "category_name": "Еда",
      "month": "2026-12",
      "limit_amount": 5000.0,
      "spent_amount": 6000.0,
      "remaining_amount": -1000.0,
      "is_exceeded": true,
      "overspending": 1000.0
    }
  ]
}
```

## Запуск тестов
```bash
python -m pytest
```
