from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app import models, repositories, schemas

def register_user(db: Session, user_data: schemas.UserCreate):
    if repositories.get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким email уже существует"
        )
    return repositories.create_user(db, user_data)

def add_account(db: Session, account_data: schemas.AccountCreate):
    if not repositories.get_user_by_id(db, account_data.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return repositories.create_account(db, account_data)

def add_category(db: Session, category_data: schemas.CategoryCreate):
    if not repositories.get_user_by_id(db, category_data.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return repositories.create_category(db, category_data)

def record_transaction(db: Session, tx_data: schemas.TransactionCreate):
    account = repositories.get_account_by_id(db, tx_data.account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Счёт не найден")

    category = repositories.get_category_by_id(db, tx_data.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

    if category.type != tx_data.type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Тип операции должен совпадать с типом выбранной категории"
        )

    if tx_data.type == "expense" and account.balance < tx_data.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недостаточно средств на счёте для проведения расхода"
        )

    if tx_data.type == "income":
        account.balance = round(account.balance + tx_data.amount, 2)
    else:
        account.balance = round(account.balance - tx_data.amount, 2)

    created_at = tx_data.created_at.replace(tzinfo=None) if tx_data.created_at else datetime.utcnow()

    db_tx = models.Transaction(
        account_id=tx_data.account_id,
        category_id=tx_data.category_id,
        amount=tx_data.amount,
        type=tx_data.type,
        description=tx_data.description,
        created_at=created_at
    )
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)
    return db_tx

def edit_transaction(db: Session, tx_id: int, updates: schemas.TransactionUpdate):
    tx = repositories.get_transaction_by_id(db, tx_id)
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Транзакция не найдена")

    category = repositories.get_category_by_id(db, updates.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

    if category.type != updates.type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Тип операции не совпадает с типом категории"
        )

    account = tx.account
    if tx.type == "income":
        account.balance = round(account.balance - tx.amount, 2)
    else:
        account.balance = round(account.balance + tx.amount, 2)

    if updates.type == "expense" and account.balance < updates.amount:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недостаточно средств на счёте после изменения операции"
        )

    if updates.type == "income":
        account.balance = round(account.balance + updates.amount, 2)
    else:
        account.balance = round(account.balance - updates.amount, 2)

    tx.category_id = updates.category_id
    tx.amount = updates.amount
    tx.type = updates.type
    tx.description = updates.description

    db.commit()
    db.refresh(tx)
    return tx

def remove_transaction(db: Session, tx_id: int):
    tx = repositories.get_transaction_by_id(db, tx_id)
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Транзакция не найдена")

    account = tx.account
    if tx.type == "income":
        if account.balance < tx.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя удалить доходную операцию: баланс счёта станет отрицательным"
            )
        account.balance = round(account.balance - tx.amount, 2)
    else:
        account.balance = round(account.balance + tx.amount, 2)

    db.delete(tx)
    db.commit()

def set_monthly_budget(db: Session, budget_data: schemas.BudgetCreate):
    category = repositories.get_category_by_id(db, budget_data.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

    if category.type != "expense":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Бюджетный лимит можно установить только для категории расходов (expense)"
        )

    existing = repositories.get_budget_by_category_and_month(db, budget_data.category_id, budget_data.month)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Лимит для категории '{category.name}' на {budget_data.month} уже установлен"
        )

    return repositories.create_budget(db, budget_data)

def get_monthly_analytics(db: Session, user_id: int, month: str) -> schemas.AnalyticsSummaryResponse:
    if not repositories.get_user_by_id(db, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    try:
        year, mon = map(int, month.split("-"))
        start_dt = datetime(year, mon, 1)
        end_dt = datetime(year + 1, 1, 1) if mon == 12 else datetime(year, mon + 1, 1)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный формат месяца. Используйте YYYY-MM")

    txs = repositories.get_user_transactions_between(db, user_id, start_dt, end_dt)
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")

    user_categories = repositories.get_categories(db, user_id=user_id, cat_type="expense")
    budgets_status = []

    for cat in user_categories:
        budget = repositories.get_budget_by_category_and_month(db, cat.id, month)
        if budget:
            spent = sum(t.amount for t in txs if t.category_id == cat.id and t.type == "expense")
            remaining = round(budget.limit_amount - spent, 2)
            is_exceeded = spent > budget.limit_amount
            overspending = round(spent - budget.limit_amount, 2) if is_exceeded else 0.0

            budgets_status.append(schemas.BudgetStatusItem(
                category_id=cat.id,
                category_name=cat.name,
                month=month,
                limit_amount=budget.limit_amount,
                spent_amount=round(spent, 2),
                remaining_amount=remaining,
                is_exceeded=is_exceeded,
                overspending=overspending
            ))

    return schemas.AnalyticsSummaryResponse(
        user_id=user_id,
        month=month,
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        net_balance_change=round(total_income - total_expense, 2),
        budgets_status=budgets_status
    )
