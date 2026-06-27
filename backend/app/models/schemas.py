from __future__ import annotations


from datetime import date as DateType
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class AccountDetails(BaseModel):
    account_holder: str | None = None
    account_number: str | None = None
    branch: str | None = None
    ifsc: str | None = None
    statement_period: str | None = None
    opening_balance: Decimal | None = None
    closing_balance: Decimal | None = None


class Transaction(BaseModel):
    date: DateType | None = None
    value_date: DateType | None = None
    description: str
    reference_number: str | None = None
    credit: Decimal = Decimal("0")
    debit: Decimal = Decimal("0")
    running_balance: Decimal
    category: str = "Other"
    balance_valid: bool = True
    warning: str | None = None


class CategorySummary(BaseModel):
    category: str
    credit: Decimal = Decimal("0")
    debit: Decimal = Decimal("0")
    count: int = 0


class MonthlySummary(BaseModel):
    month: str
    credit: Decimal = Decimal("0")
    debit: Decimal = Decimal("0")
    net: Decimal = Decimal("0")
    count: int = 0


class Analytics(BaseModel):
    total_credits: Decimal = Decimal("0")
    total_debits: Decimal = Decimal("0")
    transaction_count: int = 0
    category_summary: list[CategorySummary] = Field(default_factory=list)
    monthly_summary: list[MonthlySummary] = Field(default_factory=list)
    top_5_transactions: list[Transaction] = Field(default_factory=list)
    salary_detection: list[Transaction] = Field(default_factory=list)
    recurring_emi_detection: list[dict[str, Any]] = Field(default_factory=list)
    percentage_categorized: float = 0.0


class ParseWarning(BaseModel):
    row: int | None = None
    message: str


class UploadResponse(BaseModel):
    account_details: AccountDetails
    transactions: list[Transaction]
    analytics: Analytics
    warnings: list[ParseWarning] = Field(default_factory=list)
    pdf_type: str
    ocr_confidence_score: float | None = None
    report_ready: bool = False
