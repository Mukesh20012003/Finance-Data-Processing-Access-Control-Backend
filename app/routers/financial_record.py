import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_admin, require_analyst_or_admin
from app.models.user import User
from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.financial_record import (
    FinancialRecordCreate,
    FinancialRecordUpdate,
    FinancialRecordResponse
)

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.post("/", response_model=FinancialRecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: FinancialRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    new_record = FinancialRecord(
        amount=payload.amount,
        type=payload.type,
        category=payload.category,
        date=payload.date,
        notes=payload.notes
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return new_record


@router.get("/", response_model=list[FinancialRecordResponse])
def list_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin),
    type: RecordType | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: datetime.date | None = Query(default=None),
    end_date: datetime.date | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be greater than end_date"
        )

    query = db.query(FinancialRecord)

    if type is not None:
        query = query.filter(FinancialRecord.type == type)

    if category is not None:
        query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))

    if start_date is not None:
        query = query.filter(FinancialRecord.date >= start_date)

    if end_date is not None:
        query = query.filter(FinancialRecord.date <= end_date)

    records = (
        query.order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return records


@router.get("/{record_id}", response_model=FinancialRecordResponse)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin)
):
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    return record


@router.put("/{record_id}", response_model=FinancialRecordResponse)
def update_record(
    record_id: int,
    payload: FinancialRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    if payload.amount is not None:
        record.amount = payload.amount

    if payload.type is not None:
        record.type = payload.type

    if payload.category is not None:
        record.category = payload.category

    if payload.date is not None:
        record.date = payload.date

    if payload.notes is not None:
        record.notes = payload.notes

    db.commit()
    db.refresh(record)

    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    db.delete(record)
    db.commit()
    return None