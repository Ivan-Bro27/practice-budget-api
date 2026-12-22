from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

class AccountCreate(BaseModel):
    user_id: int
    name: str = Field(..., min_length=1, max_length=100)
    balance: float = Field(default=0.0, ge=0, description="Начальный баланс не может быть отрицательным")

class AccountResponse(BaseModel):
    id: int
    user_id: int
    name: str
    balance: float

    class Config:
        from_attributes = True

class CategoryCreate(BaseModel):
    user_id: int
    name: str = Field(..., min_length=1, max_length=100)
    type: Literal["income", "expense"]

class CategoryResponse(BaseModel):
    id: int
    user_id: int
    name: str
    type: str

    class Config:
        from_attributes = True

class TransactionCreate(BaseModel):
    account_id: int
    category_id: int
    amount: float = Field(..., gt=0, description="Сумма операции должна быть больше 0")
    type: Literal["income", "expense"]
    description: Optional[str] = None
    created_at: Optional[datetime] = None

class TransactionUpdate(BaseModel):
    category_id: int
    amount: float = Field(..., gt=0)
    type: Literal["income", "expense"]
    description: Optional[str] = None

class TransactionResponse(BaseModel):
    id: int
    account_id: int
    category_id: int
    amount: float
    type: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class BudgetCreate(BaseModel):
    category_id: int
    month: str = Field(..., pattern=r"^\d{4}-\d{2}$", description="Месяц в формате YYYY-MM")
    limit_amount: float = Field(..., gt=0, description="Лимит должен быть больше 0")

class BudgetResponse(BaseModel):
    id: int
    category_id: int
    month: str
    limit_amount: float

    class Config:
        from_attributes = True

class BudgetStatusItem(BaseModel):
    category_id: int
    category_name: str
    month: str
    limit_amount: float
    spent_amount: float
    remaining_amount: float
    is_exceeded: bool
    overspending: float

class AnalyticsSummaryResponse(BaseModel):
    user_id: int
    month: str
    total_income: float
    total_expense: float
    net_balance_change: float
    budgets_status: list[BudgetStatusItem]
