from __future__ import annotations

import logging
from pathlib import Path

import fitz
import pdfplumber
import pytesseract
from pdf2image import convert_from_path

from app.config import Settings

logger = logging.getLogger(__name__)


class PdfExtractionError(Exception):
    pass


def _assert_readable_pdf(pdf_path: Path) -> None:
    try:
        document = fitz.open(pdf_path)
    except Exception as exc:
        raise PdfExtractionError("Invalid or corrupted PDF.") from exc

    try:
        if document.is_encrypted:
            raise PdfExtractionError("Encrypted PDFs are not supported. Please upload an unlocked statement.")
        if document.page_count == 0:
            raise PdfExtractionError("PDF does not contain any pages.")
    finally:
        document.close()


def extract_text_from_pdf(pdf_path: Path) -> tuple[str, str, float | None]:
    _assert_readable_pdf(pdf_path)
    text = _extract_text_pdfplumber(pdf_path)
    if _looks_text_based(text):
        return text, "text", None
    ocr_text, confidence = _extract_text_ocr(pdf_path)
    if not ocr_text.strip():
        raise PdfExtractionError("OCR failed to extract readable text from the scanned PDF.")
    return ocr_text, "scanned", confidence


def _extract_text_pdfplumber(pdf_path: Path) -> str:
    pages: list[str] = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for index, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
                if not page_text.strip():
                    logger.info("No embedded text detected on page %s", index)
                pages.append(page_text)
    except Exception as exc:
        raise PdfExtractionError("Unable to read PDF text layer.") from exc
    return "\n".join(pages)


def _looks_text_based(text: str) -> bool:
    compact = "".join(text.split())
    return len(compact) > 200 and any(token in text.lower() for token in ["date", "balance", "statement", "hdfc"])


def _extract_text_ocr(pdf_path: Path) -> tuple[str, float | None]:
    settings = Settings()
    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    try:
        images = convert_from_path(
            str(pdf_path),
            dpi=300,
            poppler_path=settings.poppler_path,
            fmt="png",
            thread_count=2,
        )
    except Exception as exc:
        raise PdfExtractionError("Unable to convert scanned PDF pages for OCR.") from exc

    page_texts: list[str] = []
    confidences: list[float] = []
    for page_number, image in enumerate(images, start=1):
        try:
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            words = [word for word in data.get("text", []) if word and word.strip()]
            page_texts.append(" ".join(words))
            for raw_confidence in data.get("conf", []):
                try:
                    confidence = float(raw_confidence)
                except ValueError:
                    continue
                if confidence >= 0:
                    confidences.append(confidence)
        except Exception as exc:
            raise PdfExtractionError(f"OCR failed on page {page_number}.") from exc

    average_confidence = round(sum(confidences) / len(confidences), 2) if confidences else None
    return "\n".join(page_texts), average_confidence
