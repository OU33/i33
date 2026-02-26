from io import BytesIO

from PIL import Image
import pytesseract

from app.services.ocr.interfaces import OCRInput, OCRTextResult


class ImageOCRExtractor:
    def extract(self, payload: OCRInput) -> OCRTextResult:
        image = Image.open(BytesIO(payload.content))
        text = pytesseract.image_to_string(image, lang="spa+eng")
        return OCRTextResult(extracted_text=text, strategy="image_ocr")
