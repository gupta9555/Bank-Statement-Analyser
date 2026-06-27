from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

import pandas as pd

from app.models.schemas import Analytics, CategorySummary, MonthlySummary, Transaction


def build_analytics(transactions: list[Transaction]) -> Analytics:
    if not transactions:
        return Analytics()

    total_credits = sum((transaction.credit for transaction in transactions), Decimal("0"))
    total_debits = sum((transaction.debit for transaction in transactions), Decimal("0"))

    category_map: dict[str, dict[str, Decimal | int]] = defaultdict(
        lambda: {"credit": Decimal("0"), "debit": Decimal("0"), "count": 0}
    )
    monthly_map: dict[str, dict[str, Decimal | int]] = defaultdict(
        lambda: {"credit": Decimal("0"), "debit": Decimal("0"), "count": 0}
    )

    for transaction in transactions:
        category = transaction.category
        category_map[category]["credit"] += transaction.credit
        category_map[category]["debit"] += transaction.debit
        category_map[category]["count"] += 1

        month = transaction.date.strftime("%Y-%m") if transaction.date else "Unknown"
        monthly_map[month]["credit"] += transaction.credit
        monthly_map[month]["debit"] += transaction.debit
        monthly_map[month]["count"] += 1

    category_summary = [
        CategorySummary(
            category=category,
            credit=values["credit"],
            debit=values["debit"],
            count=values["count"],
        )
        for category, values in sorted(category_map.items())
    ]
    monthly_summary = [
        MonthlySummary(
            month=month,
            credit=values["credit"],
            debit=values["debit"],
            net=values["credit"] - values["debit"],
            count=values["count"],
        )
        for month, values in sorted(monthly_map.items())
    ]

    top_5_transactions = sorted(
        transactions, key=lambda item: max(item.credit, item.debit), reverse=True
    )[:5]
    salary_detection = [
        transaction
        for transaction in transactions
        if transaction.category == "Salary" or (transaction.credit > 0 and "salary" in transaction.description.lower())
    ]
    recurring_emi_detection = detect_recurring_emi(transactions)
    categorized = sum(1 for transaction in transactions if transaction.category != "Other")

    return Analytics(
        total_credits=total_credits,
        total_debits=total_debits,
        transaction_count=len(transactions),
        category_summary=category_summary,
        monthly_summary=monthly_summary,
        top_5_transactions=top_5_transactions,
        salary_detection=salary_detection,
        recurring_emi_detection=recurring_emi_detection,
        percentage_categorized=round((categorized / len(transactions)) * 100, 2),
    )


def detect_recurring_emi(transactions: list[Transaction]) -> list[dict]:
    rows = [
        {
            "description": transaction.description[:80],
            "amount": float(transaction.debit),
            "month": transaction.date.strftime("%Y-%m") if transaction.date else None,
            "category": transaction.category,
        }
        for transaction in transactions
        if transaction.debit > 0 and (transaction.category == "EMI" or "emi" in transaction.description.lower())
    ]
    if not rows:
        return []

    frame = pd.DataFrame(rows)
    frame["rounded_amount"] = frame["amount"].round(0)
    grouped = (
        frame.groupby(["rounded_amount", "category"])
        .agg(months=("month", "nunique"), count=("month", "count"), sample_description=("description", "first"))
        .reset_index()
    )
    recurring = grouped[(grouped["months"] >= 2) & (grouped["count"] >= 2)]
    return recurring.to_dict(orient="records")
