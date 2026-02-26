import re
from datetime import datetime
from decimal import Decimal


DATE_PATTERNS = [
    re.compile(r"\b(\d{4}-\d{2}-\d{2})\b"),
    re.compile(r"\b(\d{2}/\d{2}/\d{4})\b"),
]
AMOUNT_PATTERN = re.compile(r"\b(\d{1,3}(?:[\.,]\d{3})*[\.,]\d{2})\b")
INVOICE_NUMBER_PATTERN = re.compile(r"(?:factura|invoice|n[ºo\.]?)\s*[:#-]?\s*([A-Z0-9\-/]{3,})", re.IGNORECASE)
BASE_LABEL = re.compile(r"(?:base(?:\s+imponible)?)[^\d]{0,10}(\d{1,3}(?:[\.,]\d{3})*[\.,]\d{2})", re.IGNORECASE)
VAT_LABEL = re.compile(r"(?:iva|vat)[^\d]{0,10}(\d{1,3}(?:[\.,]\d{3})*[\.,]\d{2})", re.IGNORECASE)
TOTAL_LABEL = re.compile(r"(?:total)[^\d]{0,10}(\d{1,3}(?:[\.,]\d{3})*[\.,]\d{2})", re.IGNORECASE)


def _parse_date(raw: str):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def _to_decimal(raw: str) -> Decimal:
    cleaned = raw.replace(".", "").replace(",", ".") if "," in raw else raw
    return Decimal(cleaned)


def parse_invoice_text(text: str) -> tuple[dict, dict[str, float]]:
    proposed: dict = {}
    confidence: dict[str, float] = {}

    inv = INVOICE_NUMBER_PATTERN.search(text)
    proposed["invoice_number"] = inv.group(1) if inv else "SIN-NUM"
    confidence["invoice_number"] = 0.8 if inv else 0.4

    issue_date = None
    for patt in DATE_PATTERNS:
        match = patt.search(text)
        if match:
            issue_date = _parse_date(match.group(1))
            if issue_date:
                break
    proposed["issue_date"] = issue_date.isoformat() if issue_date else None
    confidence["issue_date"] = 0.75 if issue_date else 0.3

    base_m = BASE_LABEL.search(text)
    vat_m = VAT_LABEL.search(text)
    total_m = TOTAL_LABEL.search(text)
    if base_m and vat_m and total_m:
        proposed["base_amount"] = str(_to_decimal(base_m.group(1)))
        proposed["vat_amount"] = str(_to_decimal(vat_m.group(1)))
        proposed["total_amount"] = str(_to_decimal(total_m.group(1)))
        confidence["base_amount"] = 0.8
        confidence["vat_amount"] = 0.8
        confidence["total_amount"] = 0.85
    else:
        amounts = [_to_decimal(m.group(1)) for m in AMOUNT_PATTERN.finditer(text)]
        amounts_sorted = sorted(amounts)
        if len(amounts_sorted) >= 3:
            proposed["base_amount"] = str(amounts_sorted[-3])
            proposed["vat_amount"] = str(amounts_sorted[-2])
            proposed["total_amount"] = str(amounts_sorted[-1])
            confidence["base_amount"] = 0.65
            confidence["vat_amount"] = 0.65
            confidence["total_amount"] = 0.75
        else:
            proposed["base_amount"] = "0.00"
            proposed["vat_amount"] = "0.00"
            proposed["total_amount"] = "0.00"
            confidence["base_amount"] = 0.2
            confidence["vat_amount"] = 0.2
            confidence["total_amount"] = 0.2

    return proposed, confidence
