from io import BytesIO

from pypdf import PdfReader

from app.services.ocr.interfaces import OCRInput, OCRTextResult


class PDFTextExtractor:
    def extract(self, payload: OCRInput) -> OCRTextResult:
        reader = PdfReader(BytesIO(payload.content))
        text_parts: list[str] = []
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
        text = "\n".join(part.strip() for part in text_parts if part.strip())
        return OCRTextResult(extracted_text=text, strategy="pdf_text")
