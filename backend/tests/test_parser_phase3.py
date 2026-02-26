from app.services.ocr.parser import parse_invoice_text


def test_parser_extracts_date_and_amounts():
    text = """
    FACTURA N: FAC-2024-001
    Fecha: 15/01/2024
    Base imponible 100,00
    IVA 21,00
    Total 121,00
    """
    proposed, confidence = parse_invoice_text(text)

    assert proposed["invoice_number"] == "FAC-2024-001"
    assert proposed["issue_date"] == "2024-01-15"
    assert proposed["base_amount"] == "100.00"
    assert proposed["vat_amount"] == "21.00"
    assert proposed["total_amount"] == "121.00"
    assert float(confidence["invoice_number"]) > 0.5


def test_parser_handles_missing_invoice_number():
    proposed, confidence = parse_invoice_text("Documento sin numeración ni importes")
    assert proposed["invoice_number"] == "SIN-NUM"
    assert confidence["invoice_number"] < 0.5
