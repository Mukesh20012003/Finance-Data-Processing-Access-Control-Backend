from decimal import Decimal
from pydantic import BaseModel
from app.models.financial_record import RecordType


class DashboardOverview(BaseModel):
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal


class CategorySummary(BaseModel):
    category: str
    total: Decimal
    type: RecordType


class RecentActivityItem(BaseModel):
    id: int
    amount: Decimal
    type: RecordType
    category: str
    date: str
    notes: str | None = None


class MonthlyTrendItem(BaseModel):
    month: str
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal