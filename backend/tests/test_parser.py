from decimal import Decimal

from app.services.analytics import build_analytics
from app.services.parser import parse_hdfc_statement


SAMPLE_HDFC_TEXT = """
HDFC BANK Statement of Account
Account Holder Name: GOVIND SHARMA
Account No: 50100123456789
Branch: INDORE MAIN IFSC HDFC0001234
Statement Period: 01/04/2026 to 30/04/2026
Opening Balance: 10,000.00
Date Value Date Narration Withdrawal Deposit Closing Balance
01/04/2026 01/04/2026 UPI-GPAY-GROCERY REF 1234567890 500.00 0.00 9,500.00
02/04/2026 02/04/2026 NEFT SALARY ACME PVT LTD UTR 9876543210 0.00 50,000.00 59,500.00
05/04/2026 05/04/2026 NACH EMI BAJAJ FINANCE 100000000001 5,000.00 0.00 54,500.00
continued loan mandate text
10/04/2026 10/04/2026 ATM CASH WDL 2222222222 2,000.00 0.00 52,500.00
Closing Balance: 52,500.00
"""


def test_parse_hdfc_statement_extracts_account_and_all_rows():
    details, transactions, warnings = parse_hdfc_statement(SAMPLE_HDFC_TEXT)

    assert details.account_holder == "GOVIND SHARMA"
    assert details.account_number == "50100123456789"
    assert details.ifsc == "HDFC0001234"
    assert details.opening_balance == Decimal("10000.00")
    assert details.closing_balance == Decimal("52500.00")
    assert len(transactions) == 4
    assert "continued loan mandate text" in transactions[2].description
    assert all(transaction.balance_valid for transaction in transactions)
    assert warnings == []


def test_parser_validation_warns_on_balance_mismatch():
    bad_text = SAMPLE_HDFC_TEXT.replace("52,500.00", "52,000.00", 1)
    _, transactions, warnings = parse_hdfc_statement(bad_text)

    assert transactions[-1].balance_valid is False
    assert any("Balance mismatch" in warning.message for warning in warnings)


def test_analytics_detects_salary_and_percentage():
    _, transactions, _ = parse_hdfc_statement(SAMPLE_HDFC_TEXT)
    analytics = build_analytics(transactions)

    assert analytics.total_credits == Decimal("50000.00")
    assert analytics.total_debits == Decimal("7500.00")
    assert analytics.transaction_count == 4
    assert len(analytics.salary_detection) == 1
    assert analytics.percentage_categorized > 0
