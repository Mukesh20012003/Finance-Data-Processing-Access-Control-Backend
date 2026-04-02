import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field
from app.models.financial_record import RecordType


class FinancialRecordBase(BaseModel):
    amount: Decimal = Field(..., gt=0)
    type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    date: datetime.date
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordCreate(FinancialRecordBase):
    pass


class FinancialRecordUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[datetime.date] = None
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordResponse(FinancialRecordBase):
    id: int

    class Config:
        from_attributes = True