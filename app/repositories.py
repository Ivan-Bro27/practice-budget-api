from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app import models, schemas

# --- Пользователи ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_users(db: Session):
    return db.query(models.User).all()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Счета ---
def get_account_by_id(db: Session, account_id: int):
    return db.query(models.Account).filter(models.Account.id == account_id).first()

def get_accounts(db: Session, user_id: Optional[int] = None):
    query = db.query(models.Account)
    if user_id is not None:
        query = query.filter(models.Account.user_id == user_id)
    return query.all()

def create_account(db: Session, account: schemas.AccountCreate):
    db_account = models.Account(**account.model_dump())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account

# --- Категории ---
def get_category_by_id(db: Session, category_id: int):
    return db.query(models.Category).filter(models.Category.id == category_id).first()

def get_categories(db: Session, user_id: Optional[int] = None, cat_type: Optional[str] = None):
    query = db.query(models.Category)
    if user_id is not None:
        query = query.filter(models.Category.user_id == user_id)
    if cat_type is not None:
        query = query.filter(models.Category.type == cat_type)
    return query.all()

def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

# --- Транзакции ---
def get_transaction_by_id(db: Session, tx_id: int):
    return db.query(models.Transaction).filter(models.Transaction.id == tx_id).first()

def get_transactions(
    db: Session,
    category_id: Optional[int] = None,
    tx_type: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None
):
    query = db.query(models.Transaction)
    if category_id is not None:
        query = query.filter(models.Transaction.category_id == category_id)
    if tx_type is not None:
        query = query.filter(models.Transaction.type == tx_type)
    if date_from is not None:
        query = query.filter(models.Transaction.created_at >= date_from)
    if date_to is not None:
        query = query.filter(models.Transaction.created_at <= date_to)
    return query.order_by(models.Transaction.created_at.desc()).all()

# --- Бюджеты ---
def get_budget_by_category_and_month(db: Session, category_id: int, month: str):
    return db.query(models.Budget).filter(
        models.Budget.category_id == category_id,
        models.Budget.month == month
    ).first()

def get_budgets(db: Session, month: Optional[str] = None):
    query = db.query(models.Budget)
    if month is not None:
        query = query.filter(models.Budget.month == month)
    return query.all()

def create_budget(db: Session, budget: schemas.BudgetCreate):
    db_budget = models.Budget(**budget.model_dump())
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget

def get_user_transactions_between(db: Session, user_id: int, start_dt: datetime, end_dt: datetime):
    return db.query(models.Transaction).join(models.Account).filter(
        models.Account.user_id == user_id,
        models.Transaction.created_at >= start_dt,
        models.Transaction.created_at < end_dt
    ).all()
