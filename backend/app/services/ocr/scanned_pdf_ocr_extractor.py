from pdf2image import convert_from_bytes
import pytesseract

from app.services.ocr.interfaces import OCRInput, OCRTextResult


class ScannedPDFOCRExtractor:
    def extract(self, payload: OCRInput) -> OCRTextResult:
        try:
            images = convert_from_bytes(payload.content)
        except Exception as exc:
            raise RuntimeError("Scanned PDF OCR requires pdf2image/poppler in runtime") from exc

        text_blocks: list[str] = []
        for image in images:
            text_blocks.append(pytesseract.image_to_string(image, lang="spa+eng"))
        return OCRTextResult(extracted_text="\n".join(text_blocks), strategy="scanned_pdf_ocr")
