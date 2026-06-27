from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from app.category_rules import categorize
from app.models.schemas import AccountDetails, ParseWarning, Transaction

DATE_PATTERN = r"(?P<date>\d{2}/\d{2}/\d{2,4})"
AMOUNT_PATTERN = r"(?:[-+]?\d{1,3}(?:,\d{2,3})*(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)"
TRANSACTION_RE = re.compile(
    rf"^\s*{DATE_PATTERN}\s+(?P<value_date>\d{{2}}/\d{{2}}/\d{{2,4}})\s+"
    rf"(?P<body>.+?)\s+(?P<amounts>{AMOUNT_PATTERN}(?:\s+{AMOUNT_PATTERN}){{1,2}})\s*$"
)


class StatementParseError(Exception):
    pass


def parse_hdfc_statement(raw_text: str) -> tuple[AccountDetails, list[Transaction], list[ParseWarning]]:
    if not raw_text.strip():
        raise StatementParseError("No readable text found in PDF.")

    account_details = extract_account_details(raw_text)
    transactions, warnings = extract_transactions(raw_text)
    if not transactions:
        raise StatementParseError("No transactions found in statement.")

    if account_details.opening_balance is None:
        account_details.opening_balance = infer_opening_balance(transactions)
    if account_details.closing_balance is None:
        account_details.closing_balance = transactions[-1].running_balance

    warnings.extend(validate_balance_chain(transactions, account_details.opening_balance))
    return account_details, transactions, warnings


def extract_account_details(text: str) -> AccountDetails:
    normalized = re.sub(r"[ \t]+", " ", text)

    holder = _first_match(
        normalized,
        [
            r"Account\s*Holder(?:\s*Name)?\s*[:\-]\s*([A-Z][A-Z .'-]{2,})",
            r"Name\s*[:\-]\s*([A-Z][A-Z .'-]{2,})",
            r"MR\.?\s+([A-Z][A-Z .'-]{2,})",
            r"MRS\.?\s+([A-Z][A-Z .'-]{2,})",
        ],
    )
    account_number = _first_match(
        normalized,
        [
            r"Account\s*(?:No|Number)\.?\s*[:\-]?\s*([0-9Xx*]{8,20})",
            r"A/c\s*(?:No|Number)\.?\s*[:\-]?\s*([0-9Xx*]{8,20})",
        ],
    )
    branch = _first_match(
        normalized,
        [
            r"Branch\s*[:\-]\s*([A-Za-z0-9 ,.'/-]+?)(?:\s+IFSC|\s+MICR|\n|$)",
            r"Branch Name\s*[:\-]\s*([A-Za-z0-9 ,.'/-]+?)(?:\s+IFSC|\s+MICR|\n|$)",
        ],
    )
    ifsc = _first_match(normalized, [r"\bIFSC\s*(?:Code)?\s*[:\-]?\s*([A-Z]{4}0[A-Z0-9]{6})\b"])
    period = _first_match(
        normalized,
        [
            r"Statement\s*Period\s*[:\-]\s*([0-9A-Za-z/ -]+?\s+(?:to|TO|-)\s+[0-9A-Za-z/ -]+)",
            r"From\s*[:\-]?\s*([0-9/ -]{8,12})\s*To\s*[:\-]?\s*([0-9/ -]{8,12})",
        ],
    )
    if isinstance(period, tuple):
        period = f"{period[0]} to {period[1]}"

    opening = _money_match(normalized, [r"Opening\s*Balance\s*[:\-]?\s*([0-9,]+\.\d{2})"])
    closing = _money_match(normalized, [r"Closing\s*Balance\s*[:\-]?\s*([0-9,]+\.\d{2})"])

    return AccountDetails(
        account_holder=_clean(holder),
        account_number=_clean(account_number),
        branch=_clean(branch),
        ifsc=_clean(ifsc),
        statement_period=_clean(period),
        opening_balance=opening,
        closing_balance=closing,
    )


def extract_transactions(text: str) -> tuple[list[Transaction], list[ParseWarning]]:
    warnings: list[ParseWarning] = []
    transactions: list[Transaction] = []
    pending: dict[str, object] | None = None

    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line.strip())
        if not line or _is_header_or_footer(line):
            continue

        match = TRANSACTION_RE.match(line)
        if match:
            if pending:
                transactions.append(_transaction_from_pending(pending, len(transactions) + 1, warnings))
            pending = _start_pending(match)
            continue

        if pending and not re.match(r"^\d{2}/\d{2}/\d{2,4}\b", line):
            pending["description"] = f"{pending['description']} {line}".strip()

    if pending:
        transactions.append(_transaction_from_pending(pending, len(transactions) + 1, warnings))

    return transactions, warnings


def validate_balance_chain(transactions: list[Transaction], opening_balance: Decimal | None) -> list[ParseWarning]:
    warnings: list[ParseWarning] = []
    previous = opening_balance if opening_balance is not None else infer_opening_balance(transactions)
    for index, transaction in enumerate(transactions, start=1):
        expected = money(previous + transaction.credit - transaction.debit)
        actual = money(transaction.running_balance)
        if expected != actual:
            transaction.balance_valid = False
            transaction.warning = f"Balance mismatch: expected {expected}, found {actual}"
            warnings.append(ParseWarning(row=index, message=transaction.warning))
        previous = transaction.running_balance
    return warnings


def infer_opening_balance(transactions: list[Transaction]) -> Decimal | None:
    if not transactions:
        return None
    first = transactions[0]
    return money(first.running_balance - first.credit + first.debit)


def _start_pending(match: re.Match[str]) -> dict[str, object]:
    amounts = [item.group(0) for item in re.finditer(AMOUNT_PATTERN, match.group("amounts"))]
    debit = Decimal("0")
    credit = Decimal("0")
    balance = _parse_money(amounts[-1])
    if len(amounts) == 2:
        body = match.group("body")
        amount = _parse_money(amounts[0])
        if re.search(r"\b(cr|credit|deposit)\b", body, re.IGNORECASE):
            credit = amount
        else:
            debit = amount
    else:
        debit = _parse_money(amounts[0])
        credit = _parse_money(amounts[1])

    description, reference = _split_reference(match.group("body"))
    return {
        "date": _parse_date(match.group("date")),
        "value_date": _parse_date(match.group("value_date")),
        "description": description,
        "reference_number": reference,
        "credit": credit,
        "debit": debit,
        "running_balance": balance,
    }


def _transaction_from_pending(
    pending: dict[str, object], row: int, warnings: list[ParseWarning]
) -> Transaction:
    description = str(pending["description"]).strip()
    if not description:
        warnings.append(ParseWarning(row=row, message="Transaction has an empty description."))
        description = "Unspecified transaction"
    return Transaction(
        date=pending["date"],
        value_date=pending["value_date"],
        description=description,
        reference_number=pending.get("reference_number"),
        credit=money(pending["credit"]),
        debit=money(pending["debit"]),
        running_balance=money(pending["running_balance"]),
        category=categorize(description),
    )


def _split_reference(body: str) -> tuple[str, str | None]:
    ref_patterns = [
        r"\b(?:REF|REFERENCE|RRN|UTR|CHEQUE|CHQ|IMPS|NEFT|UPI)[\s:/-]*([A-Z0-9]{6,})\b",
        r"\b([0-9]{10,})\b",
    ]
    reference = None
    for pattern in ref_patterns:
        match = re.search(pattern, body, re.IGNORECASE)
        if match:
            reference = match.group(1)
            break
    return body.strip(), reference


def _is_header_or_footer(line: str) -> bool:
    lowered = line.lower()
    ignored = [
        "statement of account",
        "hdfc bank",
        "page no",
        "date narration",
        "date value date",
        "withdrawal",
        "deposit",
        "closing balance",
        "opening balance",
        "this is a computer generated statement",
    ]
    return any(token in lowered for token in ignored)


def _parse_money(value: str) -> Decimal:
    cleaned = value.replace(",", "").replace("Cr", "").replace("Dr", "").strip()
    try:
        return money(Decimal(cleaned))
    except InvalidOperation as exc:
        raise StatementParseError(f"Unable to parse amount: {value}") from exc


def money(value: Decimal | object) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _parse_date(value: str):
    for fmt in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise StatementParseError(f"Unable to parse date: {value}")


def _first_match(text: str, patterns: list[str]):
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            groups = match.groups()
            return groups if len(groups) > 1 else groups[0]
    return None


def _money_match(text: str, patterns: list[str]) -> Decimal | None:
    value = _first_match(text, patterns)
    return _parse_money(value) if value else None


def _clean(value):
    if value is None:
        return None
    if isinstance(value, tuple):
        return " to ".join(value)
    return re.sub(r"\s+", " ", str(value)).strip(" :-")
