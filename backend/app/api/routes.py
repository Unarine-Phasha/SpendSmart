from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.security import get_current_user
from app.database import get_db
from app.models.entities import Budget, Category, Transaction, TransactionType, User
from app.schemas.finance import BudgetCreate, BudgetOut, CategoryCreate, CategoryOut, TransactionCreate, TransactionOut, UserOut, UserUpdate

router = APIRouter()

@router.get("/profile", response_model=UserOut)
def profile(user: User = Depends(get_current_user)):
    return user

@router.patch("/profile", response_model=UserOut)
def update_profile(payload: UserUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    existing = db.scalar(select(User).where(func.lower(User.email) == payload.email.lower(), User.id != user.id))
    if existing:
        raise HTTPException(409, "Email is already registered")
    user.full_name, user.email = payload.full_name.strip(), payload.email.lower()
    db.commit(); db.refresh(user)
    return user

@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Category).where(Category.user_id == user.id).order_by(Category.type, Category.name)).all()

@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    category = Category(user_id=user.id, name=payload.name.strip(), type=payload.type)
    db.add(category)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "A category with that name and type already exists")
    db.refresh(category); return category

@router.get("/transactions", response_model=list[TransactionOut])
def list_transactions(db: Session = Depends(get_db), user: User = Depends(get_current_user), start: date | None = None, end: date | None = None, category_id: int | None = None, type: TransactionType | None = None, q: str | None = Query(default=None, max_length=100)):
    stmt = select(Transaction, Category.name).join(Category, Transaction.category_id == Category.id).where(Transaction.user_id == user.id)
    if start: stmt = stmt.where(Transaction.date >= start)
    if end: stmt = stmt.where(Transaction.date <= end)
    if category_id: stmt = stmt.where(Transaction.category_id == category_id)
    if type: stmt = stmt.where(Transaction.type == type)
    if q: stmt = stmt.where(Transaction.description.ilike(f"%{q}%"))
    stmt = stmt.order_by(Transaction.date.desc(), Transaction.id.desc())
    return [TransactionOut(id=t.id, category_id=t.category_id, category_name=name, type=t.type, amount=t.amount, date=t.date, description=t.description) for t, name in db.execute(stmt).all()]

@router.post("/transactions", response_model=TransactionOut, status_code=201)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    category = db.scalar(select(Category).where(Category.id == payload.category_id, Category.user_id == user.id))
    if not category or category.type != payload.type: raise HTTPException(422, "Choose one of your categories with the matching transaction type")
    item = Transaction(user_id=user.id, category_id=category.id, type=payload.type, amount=payload.amount, date=payload.date, description=payload.description.strip())
    db.add(item); db.commit(); db.refresh(item)
    return TransactionOut(id=item.id, category_id=item.category_id, category_name=category.name, type=item.type, amount=item.amount, date=item.date, description=item.description)

@router.put("/transactions/{transaction_id}", response_model=TransactionOut)
def update_transaction(transaction_id: int, payload: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item: raise HTTPException(404, "Transaction not found")
    category = db.scalar(select(Category).where(Category.id == payload.category_id, Category.user_id == user.id, Category.type == payload.type))
    if not category: raise HTTPException(422, "Choose one of your categories with the matching transaction type")
    item.category_id, item.type, item.amount, item.date, item.description = category.id, payload.type, payload.amount, payload.date, payload.description.strip()
    db.commit(); db.refresh(item)
    return TransactionOut(id=item.id, category_id=item.category_id, category_name=category.name, type=item.type, amount=item.amount, date=item.date, description=item.description)

@router.delete("/transactions/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item: raise HTTPException(404, "Transaction not found")
    db.delete(item); db.commit(); return None

@router.get("/budgets", response_model=list[BudgetOut])
def list_budgets(year: int = Query(ge=2000, le=2100), month: int = Query(ge=1, le=12), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(select(Budget, Category.name).join(Category, Budget.category_id == Category.id).where(Budget.user_id == user.id, Budget.year == year, Budget.month == month)).all()
    result = []
    for budget, name in rows:
        spent = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, Transaction.category_id == budget.category_id, Transaction.type == TransactionType.expense, func.extract("year", Transaction.date) == year, func.extract("month", Transaction.date) == month)) or Decimal("0.00")
        remaining = budget.limit_amount - spent
        pct = float(spent / budget.limit_amount * 100)
        warning = "Over budget" if pct >= 100 else "Near budget" if pct >= 80 else None
        result.append(BudgetOut(id=budget.id, category_id=budget.category_id, category_name=name, year=year, month=month, limit_amount=budget.limit_amount, spent=spent, remaining=remaining, usage_percent=round(pct, 1), warning=warning))
    return result

@router.post("/budgets", response_model=BudgetOut, status_code=201)
def upsert_budget(payload: BudgetCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    category = db.scalar(select(Category).where(Category.id == payload.category_id, Category.user_id == user.id, Category.type == TransactionType.expense))
    if not category: raise HTTPException(422, "Budgets require one of your expense categories")
    budget = db.scalar(select(Budget).where(Budget.user_id == user.id, Budget.category_id == category.id, Budget.year == payload.year, Budget.month == payload.month))
    if budget: budget.limit_amount = payload.limit_amount
    else:
        budget = Budget(user_id=user.id, category_id=category.id, year=payload.year, month=payload.month, limit_amount=payload.limit_amount); db.add(budget)
    db.commit(); db.refresh(budget)
    spent = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, Transaction.category_id == category.id, Transaction.type == TransactionType.expense, func.extract("year", Transaction.date) == payload.year, func.extract("month", Transaction.date) == payload.month)) or Decimal("0.00")
    pct = float(spent / budget.limit_amount * 100)
    return BudgetOut(id=budget.id, category_id=category.id, category_name=category.name, year=payload.year, month=payload.month, limit_amount=budget.limit_amount, spent=spent, remaining=budget.limit_amount-spent, usage_percent=round(pct, 1), warning="Over budget" if pct >= 100 else "Near budget" if pct >= 80 else None)

@router.delete("/budgets/{budget_id}", status_code=204)
def delete_budget(budget_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    budget = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user.id))
    if not budget: raise HTTPException(404, "Budget not found")
    db.delete(budget); db.commit(); return None

@router.get("/dashboard")
def dashboard(year: int = Query(ge=2000, le=2100), month: int = Query(ge=1, le=12), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    period = (func.extract("year", Transaction.date) == year, func.extract("month", Transaction.date) == month)
    totals = db.execute(select(Transaction.type, func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, *period).group_by(Transaction.type)).all()
    by_type = {str(t.value if hasattr(t, "value") else t): Decimal(v) for t, v in totals}
    income, expenses = by_type.get("income", Decimal("0")), by_type.get("expense", Decimal("0"))
    budget_total = db.scalar(select(func.coalesce(func.sum(Budget.limit_amount), 0)).where(Budget.user_id == user.id, Budget.year == year, Budget.month == month)) or Decimal("0")
    budget_spent = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).join(Budget, Budget.category_id == Transaction.category_id).where(Budget.user_id == user.id, Budget.year == year, Budget.month == month, Transaction.user_id == user.id, Transaction.type == TransactionType.expense, func.extract("year", Transaction.date) == year, func.extract("month", Transaction.date) == month)) or Decimal("0")
    spent_by_category = db.execute(select(Category.name, func.sum(Transaction.amount)).join(Transaction, Transaction.category_id == Category.id).where(Transaction.user_id == user.id, Transaction.type == TransactionType.expense, *period).group_by(Category.name).order_by(func.sum(Transaction.amount).desc())).all()
    months = []
    for offset in range(5, -1, -1):
        idx = year * 12 + (month - 1) - offset; y, m = divmod(idx, 12); m += 1
        vals = db.execute(select(Transaction.type, func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, func.extract("year", Transaction.date) == y, func.extract("month", Transaction.date) == m).group_by(Transaction.type)).all()
        d = {str(t.value if hasattr(t, "value") else t): float(v) for t, v in vals}
        months.append({"label": f"{y}-{m:02d}", "income": d.get("income", 0), "expenses": d.get("expense", 0)})
    latest = db.execute(select(Transaction, Category.name).join(Category, Transaction.category_id == Category.id).where(Transaction.user_id == user.id).order_by(Transaction.date.desc(), Transaction.id.desc()).limit(6)).all()
    return {"income": income, "expenses": expenses, "balance": income-expenses, "budget_total": budget_total, "budget_remaining": budget_total-budget_spent, "highest_spending_category": spent_by_category[0][0] if spent_by_category else None, "spending_by_category": [{"name": n, "amount": v} for n, v in spent_by_category], "monthly_comparison": months, "recent_transactions": [TransactionOut(id=t.id, category_id=t.category_id, category_name=n, type=t.type, amount=t.amount, date=t.date, description=t.description) for t,n in latest]}



