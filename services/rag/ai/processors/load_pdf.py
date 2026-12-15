import pdfplumber

from pdfplumber.pdf import PDF
from typing import Any
from rag.ai.utils.text_utils import (
    detect_repeated_lines,
    clean_page_text,
    remove_repeated_lines,
)


def extract_pdf_pages(pdf: PDF, source_file: str) -> dict[str, Any]:
    raw_pages = [page.extract_text() for page in pdf.pages]

    if all(not text and not text.strip() for text in raw_pages):
        raise ValueError("not")

    repeated_lines = detect_repeated_lines(
        pages_raw_text=raw_pages, min_repeat_fraction=0.5
    )
    results = []

    for index, raw_text in enumerate(raw_pages):
        page_number = index + 1
        if not raw_text or not raw_text.strip():
            results.append(
                {
                    "text": raw_text,
                    "page": page_number,
                    "source_file": source_file,
                    "empty": True,
                }
            )
        text_no_headers = remove_repeated_lines(
            text=raw_text, repeated_lines=repeated_lines
        )
        cleaned_text = clean_page_text(text_no_headers)
        results.append(
            {
                "text": cleaned_text,
                "page": page_number,
                "source_file": source_file,
                "empty": False,
            }
        )
    return results