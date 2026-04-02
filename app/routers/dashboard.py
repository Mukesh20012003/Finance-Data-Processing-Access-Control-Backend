from decimal import Decimal
from fastapi import APIRouter, Depends
from sqlalchemy import func, case, extract
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.dashboard import (
    DashboardOverview,
    CategorySummary,
    RecentActivityItem,
    MonthlyTrendItem
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=DashboardOverview)
def get_dashboard_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_income = db.query(
        func.coalesce(func.sum(FinancialRecord.amount), 0)
    ).filter(FinancialRecord.type == RecordType.income).scalar()

    total_expense = db.query(
        func.coalesce(func.sum(FinancialRecord.amount), 0)
    ).filter(FinancialRecord.type == RecordType.expense).scalar()

    net_balance = Decimal(total_income) - Decimal(total_expense)

    return DashboardOverview(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=net_balance
    )


@router.get("/category-summary", response_model=list[CategorySummary])
def get_category_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    results = (
        db.query(
            FinancialRecord.category,
            FinancialRecord.type,
            func.coalesce(func.sum(FinancialRecord.amount), 0).label("total")
        )
        .group_by(FinancialRecord.category, FinancialRecord.type)
        .order_by(FinancialRecord.type, func.sum(FinancialRecord.amount).desc())
        .all()
    )

    return [
        CategorySummary(
            category=row.category,
            type=row.type,
            total=row.total
        )
        for row in results
    ]


@router.get("/recent-activity", response_model=list[RecentActivityItem])
def get_recent_activity(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    records = (
        db.query(FinancialRecord)
        .order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
        .limit(limit)
        .all()
    )

    return [
        RecentActivityItem(
            id=record.id,
            amount=record.amount,
            type=record.type,
            category=record.category,
            date=str(record.date),
            notes=record.notes
        )
        for record in records
    ]


@router.get("/monthly-trends", response_model=list[MonthlyTrendItem])
def get_monthly_trends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    results = (
        db.query(
            extract("year", FinancialRecord.date).label("year"),
            extract("month", FinancialRecord.date).label("month"),
            func.coalesce(
                func.sum(
                    case(
                        (FinancialRecord.type == RecordType.income, FinancialRecord.amount),
                        else_=0
                    )
                ),
                0
            ).label("total_income"),
            func.coalesce(
                func.sum(
                    case(
                        (FinancialRecord.type == RecordType.expense, FinancialRecord.amount),
                        else_=0
                    )
                ),
                0
            ).label("total_expense"),
        )
        .group_by(
            extract("year", FinancialRecord.date),
            extract("month", FinancialRecord.date)
        )
        .order_by(
            extract("year", FinancialRecord.date),
            extract("month", FinancialRecord.date)
        )
        .all()
    )

    trends = []
    for row in results:
        total_income = Decimal(row.total_income)
        total_expense = Decimal(row.total_expense)
        net_balance = total_income - total_expense

        month_str = f"{int(row.year)}-{int(row.month):02d}"

        trends.append(
            MonthlyTrendItem(
                month=month_str,
                total_income=total_income,
                total_expense=total_expense,
                net_balance=net_balance
            )
        )

    return trends