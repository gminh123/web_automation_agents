from __future__ import annotations

import requests
import fitz  # PyMuPDF
from typing import Optional
import logging
from ..state import ExtractedContent

logger = logging.getLogger(__name__)


class PDFDownloadAndParseClient:
    """
    PDF downloader + extractor using PyMuPDF.
    """

    def download_and_parse(self, pdf_url: str, doc_id: str) -> Optional[ExtractedContent]:
        try:
            print(f"[PDF] Tải PDF từ: {pdf_url}")
            response = requests.get(pdf_url, timeout=30)
            response.raise_for_status()
            pdf_bytes = response.content
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            print(f"[PDF] ✅ Tải thành công PDF, số trang: {doc.page_count}")
        except requests.exceptions.RequestException as e:
            print(f"[PDF] ❌ Lỗi tải PDF {doc_id}: {type(e).__name__} - {str(e)[:100]}")
            logger.error(f"PDF download failed for {doc_id}: {e}")
            return None
        except Exception as e:
            print(f"[PDF] ❌ Lỗi mở PDF {doc_id}: {type(e).__name__} - {str(e)[:100]}")
            logger.error(f"PDF parse failed for {doc_id}: {e}")
            return None

        full_text = ""
        for page in doc:
            full_text += page.get_text()

        print(f"[PDF] Trích xuất text thành công, độ dài: {len(full_text)} ký tự")

        # Improved heuristics - tìm kiếm theo từ khóa case-insensitive
        sections = {
            "abstract": self._extract_section(full_text, ["abstract", "tóm tắt"], ["introduction", "giới thiệu"]),
            "introduction": self._extract_section(full_text, ["introduction", "giới thiệu"], ["method", "methods", "phương pháp"]),
            "methods": self._extract_section(full_text, ["method", "methods", "phương pháp"], ["result", "results", "kết quả"]),
            "results": self._extract_section(full_text, ["result", "results", "kết quả"], ["conclusion", "kết luận"]),
            "conclusion": self._extract_section(full_text, ["conclusion", "kết luận"], []),
        }

        # Log section extraction results
        for section_name, section_content in sections.items():
            print(f"[PDF] Section '{section_name}': {len(section_content)} ký tự")

        return ExtractedContent(
            doc_id=doc_id,
            source="pdf",
            sections=sections,
            raw_text=full_text,
        )

    def _extract_section(self, text: str, start_keywords: list, end_keywords: list) -> str:
        text_lower = text.lower()

        start_idx = None
        for key in start_keywords:
            idx = text_lower.find(key)
            if idx != -1:
                start_idx = idx
                break

        if start_idx is None:
            return ""

        end_idx = None
        for key in end_keywords:
            idx = text_lower.find(key, start_idx + 20)
            if idx != -1:
                end_idx = idx
                break

        if end_idx:
            return text[start_idx:end_idx].strip()
        return text[start_idx:].strip()
