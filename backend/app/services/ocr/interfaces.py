from dataclasses import dataclass
from typing import Protocol


@dataclass
class OCRInput:
    file_name: str
    content_type: str | None
    content: bytes


@dataclass
class OCRTextResult:
    extracted_text: str
    strategy: str


class TextExtractor(Protocol):
    def extract(self, payload: OCRInput) -> OCRTextResult:
        ...
