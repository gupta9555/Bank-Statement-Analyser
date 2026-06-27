from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.models.schemas import AccountDetails, Analytics, Transaction


def generate_excel_report(
    account_details: AccountDetails,
    transactions: list[Transaction],
    analytics: Analytics,
    output_path: Path,
) -> Path:
    workbook = Workbook()
    account_sheet = workbook.active
    account_sheet.title = "Account Details"
    ledger_sheet = workbook.create_sheet("Complete Ledger")
    analytics_sheet = workbook.create_sheet("Analytics Summary")

    _write_account_details(account_sheet, account_details)
    _write_ledger(ledger_sheet, transactions)
    _write_analytics(analytics_sheet, analytics)

    for sheet in workbook.worksheets:
        _format_sheet(sheet)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)
    return output_path


def generate_csv(transactions: list[Transaction], output_path: Path) -> Path:
    import pandas as pd

    rows = [_transaction_dict(transaction) for transaction in transactions]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    return output_path


def generate_json(
    account_details: AccountDetails,
    transactions: list[Transaction],
    analytics: Analytics,
    output_path: Path,
) -> Path:
    payload: dict[str, Any] = {
        "account_details": account_details.model_dump(mode="json"),
        "transactions": [transaction.model_dump(mode="json") for transaction in transactions],
        "analytics": analytics.model_dump(mode="json"),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def _write_account_details(sheet, details: AccountDetails) -> None:
    sheet.append(["Field", "Value"])
    for key, value in details.model_dump().items():
        sheet.append([key.replace("_", " ").title(), value])


def _write_ledger(sheet, transactions: list[Transaction]) -> None:
    headers = [
        "Date",
        "Value Date",
        "Description",
        "Reference Number",
        "Credit",
        "Debit",
        "Running Balance",
        "Category",
        "Balance Valid",
        "Warning",
    ]
    sheet.append(headers)
    for transaction in transactions:
        sheet.append(
            [
                transaction.date,
                transaction.value_date,
                transaction.description,
                transaction.reference_number,
                float(transaction.credit),
                float(transaction.debit),
                float(transaction.running_balance),
                transaction.category,
                transaction.balance_valid,
                transaction.warning,
            ]
        )


def _write_analytics(sheet, analytics: Analytics) -> None:
    sheet.append(["Metric", "Value"])
    sheet.append(["Total Credits", float(analytics.total_credits)])
    sheet.append(["Total Debits", float(analytics.total_debits)])
    sheet.append(["Transaction Count", analytics.transaction_count])
    sheet.append(["Percentage Categorized", analytics.percentage_categorized])
    sheet.append([])
    sheet.append(["Category", "Credit", "Debit", "Count"])
    for item in analytics.category_summary:
        sheet.append([item.category, float(item.credit), float(item.debit), item.count])
    sheet.append([])
    sheet.append(["Month", "Credit", "Debit", "Net", "Count"])
    for item in analytics.monthly_summary:
        sheet.append([item.month, float(item.credit), float(item.debit), float(item.net), item.count])
    sheet.append([])
    sheet.append(["Top Transactions", "Credit", "Debit", "Category"])
    for transaction in analytics.top_5_transactions:
        sheet.append([transaction.description, float(transaction.credit), float(transaction.debit), transaction.category])


def _format_sheet(sheet) -> None:
    header_fill = PatternFill("solid", fgColor="1F2937")
    header_font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for row in sheet.iter_rows():
        for cell in row:
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if cell.row == 1 or str(cell.value) in {"Category", "Month", "Top Transactions"}:
                cell.font = header_font
                cell.fill = header_fill
            if isinstance(cell.value, float):
                cell.number_format = '#,##0.00'

    for column_cells in sheet.columns:
        length = max(len(str(cell.value or "")) for cell in column_cells)
        width = min(max(length + 2, 12), 55)
        sheet.column_dimensions[get_column_letter(column_cells[0].column)].width = width


def _transaction_dict(transaction: Transaction) -> dict[str, Any]:
    return transaction.model_dump(mode="json")
