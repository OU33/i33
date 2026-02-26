from app.services.ocr.image_ocr_extractor import ImageOCRExtractor
from app.services.ocr.interfaces import OCRInput, OCRTextResult
from app.services.ocr.parser import parse_invoice_text
from app.services.ocr.pdf_text_extractor import PDFTextExtractor
from app.services.ocr.scanned_pdf_ocr_extractor import ScannedPDFOCRExtractor


class OCROrchestrator:
    def __init__(self) -> None:
        self.pdf_text_extractor = PDFTextExtractor()
        self.image_extractor = ImageOCRExtractor()
        self.scanned_pdf_extractor = ScannedPDFOCRExtractor()

    def extract_and_parse(self, payload: OCRInput) -> tuple[OCRTextResult, dict, dict[str, float]]:
        extractor_result = self._extract_text(payload)
        proposed, confidence = parse_invoice_text(extractor_result.extracted_text)
        return extractor_result, proposed, confidence

    def _extract_text(self, payload: OCRInput) -> OCRTextResult:
        content_type = (payload.content_type or "").lower()
        file_name = payload.file_name.lower()

        if content_type.startswith("image/") or file_name.endswith((".png", ".jpg", ".jpeg", ".tiff")):
            return self.image_extractor.extract(payload)

        if content_type == "application/pdf" or file_name.endswith(".pdf"):
            text_result = self.pdf_text_extractor.extract(payload)
            if text_result.extracted_text.strip():
                return text_result
            return self.scanned_pdf_extractor.extract(payload)

        raise ValueError("Unsupported file type for OCR")
