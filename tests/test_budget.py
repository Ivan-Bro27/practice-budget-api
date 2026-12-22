from datetime import datetime
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_budget_and_transactions_flow():
    ts = int(datetime.now().timestamp())

    # 1. Создаём пользователя, счёт и категорию расходов
    user_res = client.post("/users", json={"name": "Иван Тест", "email": f"ivan_{ts}@mail.ru"})
    assert user_res.status_code == 201
    user_id = user_res.json()["id"]

    acc_res = client.post("/accounts", json={"user_id": user_id, "name": "Основная карта", "balance": 10000.0})
    assert acc_res.status_code == 201
    acc_id = acc_res.json()["id"]

    cat_res = client.post("/categories", json={"user_id": user_id, "name": "Продукты", "type": "expense"})
    assert cat_res.status_code == 201
    cat_id = cat_res.json()["id"]

    # 2. Устанавливаем месячный лимит 5000 руб. на 2026-12 -> 201
    b_res = client.post("/budgets", json={"category_id": cat_id, "month": "2026-12", "limit_amount": 5000.0})
    assert b_res.status_code == 201

    # 3. Дубликат лимита на тот же месяц -> 409 Conflict
    b_dup = client.post("/budgets", json={"category_id": cat_id, "month": "2026-12", "limit_amount": 7000.0})
    assert b_dup.status_code == 409

    # 4. Проводим расход 6000 руб. (превышение лимита 5000 руб.) -> 201
    tx_res = client.post("/transactions", json={
        "account_id": acc_id,
        "category_id": cat_id,
        "amount": 6000.0,
        "type": "expense",
        "description": "Закупка продуктов",
        "created_at": "2026-12-15T14:00:00"
    })
    assert tx_res.status_code == 201

    # 5. Попытка потратить больше остатка на счёте (осталось 4000, пытаемся 5000) -> 400
    tx_over = client.post("/transactions", json={
        "account_id": acc_id,
        "category_id": cat_id,
        "amount": 5000.0,
        "type": "expense"
    })
    assert tx_over.status_code == 400

    # 6. Проверка аналитики перерасхода
    an_res = client.get(f"/analytics/summary?user_id={user_id}&month=2026-12")
    assert an_res.status_code == 200
    data = an_res.json()
    assert data["total_expense"] == 6000.0
    assert data["budgets_status"][0]["is_exceeded"] is True
    assert data["budgets_status"][0]["overspending"] == 1000.0
