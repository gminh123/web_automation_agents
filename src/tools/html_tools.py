# src/tools/html_tools.py
from __future__ import annotations

import requests
from bs4 import BeautifulSoup
from readability import Document
from typing import Optional
import logging
from ..state import ExtractedContent

logger = logging.getLogger(__name__)


class HTMLDownloadAndParseClient:
    """
    Dùng Readability để lấy nội dung chính từ 1 trang HTML.
    """

    def download_and_parse(self, url: str, doc_id: str) -> Optional[ExtractedContent]:
        try:
            print(f"[HTML] Tải HTML từ: {url}")
            html = requests.get(url, timeout=15).text
            print(f"[HTML] Tải thành công, độ dài HTML: {len(html)} ký tự")
        except requests.exceptions.RequestException as e:
            print(f"[HTML] Lỗi tải {doc_id}: {type(e).__name__} - {str(e)[:100]}")
            logger.error(f"HTML download failed for {doc_id}: {e}")
            return None
        except Exception as e:
            print(f"[HTML] Lỗi không xác định {doc_id}: {type(e).__name__} - {str(e)[:100]}")
            logger.error(f"HTML fetch failed for {doc_id}: {e}")
            return None

        try:
            article = Document(html).summary()
            soup = BeautifulSoup(article, "html.parser")
            text = soup.get_text("\n", strip=True)
            print(f"[HTML] Parse thành công, text length: {len(text)} ký tự")
        except Exception as e:
            print(f"[HTML] Lỗi parse Readability {doc_id}: {type(e).__name__}")
            # Fallback: extract all text from HTML
            try:
                soup = BeautifulSoup(html, "html.parser")
                text = soup.get_text("\n", strip=True)
                print(f"[HTML] Fallback parse thành công: {len(text)} ký tự")
            except Exception as e2:
                print(f"[HTML] Fallback parse cũng thất bại: {e2}")
                logger.error(f"HTML parse failed for {doc_id}: {e}")
                return None

        if not text or len(text) < 100:
            print(f"[HTML]      Text quá ngắn (<100 ký tự), bỏ qua {doc_id}")
            return None

        return ExtractedContent(
            doc_id=doc_id,
            source="html",
            sections={"main": text},
            raw_text=text,
        )
