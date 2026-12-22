from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app import schemas, services, repositories

router = APIRouter()

# --- Пользователи ---
@router.post("/users", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return services.register_user(db, user)

@router.get("/users", response_model=List[schemas.UserResponse], tags=["Users"])
def list_users(db: Session = Depends(get_db)):
    return repositories.get_users(db)

# --- Счета ---
@router.post("/accounts", response_model=schemas.AccountResponse, status_code=status.HTTP_201_CREATED, tags=["Accounts"])
def create_account(account: schemas.AccountCreate, db: Session = Depends(get_db)):
    return services.add_account(db, account)

@router.get("/accounts", response_model=List[schemas.AccountResponse], tags=["Accounts"])
def list_accounts(user_id: Optional[int] = None, db: Session = Depends(get_db)):
    return repositories.get_accounts(db, user_id=user_id)

# --- Категории ---
@router.post("/categories", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED, tags=["Categories"])
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    return services.add_category(db, category)

@router.get("/categories", response_model=List[schemas.CategoryResponse], tags=["Categories"])
def list_categories(user_id: Optional[int] = None, type: Optional[str] = None, db: Session = Depends(get_db)):
    return repositories.get_categories(db, user_id=user_id, cat_type=type)

# --- Транзакции ---
@router.post("/transactions", response_model=schemas.TransactionResponse, status_code=status.HTTP_201_CREATED, tags=["Transactions"])
def create_transaction(tx: schemas.TransactionCreate, db: Session = Depends(get_db)):
    return services.record_transaction(db, tx)

@router.get("/transactions", response_model=List[schemas.TransactionResponse], tags=["Transactions"])
def list_transactions(
    category_id: Optional[int] = None,
    type: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    return repositories.get_transactions(db, category_id=category_id, tx_type=type, date_from=date_from, date_to=date_to)

@router.put("/transactions/{tx_id}", response_model=schemas.TransactionResponse, tags=["Transactions"])
def update_transaction(tx_id: int, updates: schemas.TransactionUpdate, db: Session = Depends(get_db)):
    return services.edit_transaction(db, tx_id, updates)

@router.delete("/transactions/{tx_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Transactions"])
def delete_transaction(tx_id: int, db: Session = Depends(get_db)):
    services.remove_transaction(db, tx_id)

# --- Бюджеты и Аналитика ---
@router.post("/budgets", response_model=schemas.BudgetResponse, status_code=status.HTTP_201_CREATED, tags=["Budgets"])
def create_budget(budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    return services.set_monthly_budget(db, budget)

@router.get("/budgets", response_model=List[schemas.BudgetResponse], tags=["Budgets"])
def list_budgets(month: Optional[str] = None, db: Session = Depends(get_db)):
    return repositories.get_budgets(db, month=month)

@router.get("/analytics/summary", response_model=schemas.AnalyticsSummaryResponse, tags=["Analytics"])
def get_analytics_summary(user_id: int, month: str = "2026-12", db: Session = Depends(get_db)):
    return services.get_monthly_analytics(db, user_id, month)
