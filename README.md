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

## Запуск тестов
```bash
pytest
```
