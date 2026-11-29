from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models.entities import TransactionType

class UserCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
class UserUpdate(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)
class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    type: TransactionType
class CategoryOut(BaseModel):
    id: int
    name: str
    type: TransactionType
    model_config = ConfigDict(from_attributes=True)
class TransactionCreate(BaseModel):
    category_id: int
    type: TransactionType
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    date: date
    description: str = Field(default="", max_length=240)
class TransactionOut(BaseModel):
    id: int
    category_id: int
    category_name: str
    type: TransactionType
    amount: Decimal
    date: date
    description: str
    model_config = ConfigDict(from_attributes=True)
class BudgetCreate(BaseModel):
    category_id: int
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    limit_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
class BudgetOut(BaseModel):
    id: int
    category_id: int
    category_name: str
    year: int
    month: int
    limit_amount: Decimal
    spent: Decimal
    remaining: Decimal
    usage_percent: float
    warning: str | None

