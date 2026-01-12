from __future__ import annotations

from typing import List

from ..state import SystemState, ExtractedContent
from ..tools.pdf_tools import PDFDownloadAndParseClient
from ..tools.html_tools import HTMLDownloadAndParseClient


class ContentExtractorAgent:
    """
    Agent trích xuất nội dung từ URLs: PDF hoặc HTML.
    - Ưu tiên PDF nếu có pdf_url.
    - Nếu không, thử HTML từ url.
    """

    def __init__(self, max_papers: int = 5) -> None:
        self.pdf_client = PDFDownloadAndParseClient()
        self.html_client = HTMLDownloadAndParseClient()
        self.max_papers = max_papers

    def run(self, state: SystemState) -> SystemState:
        extracted: List[ExtractedContent] = list(state.extracted_contents)

        print(f"\n[ContentExtractor] Bắt đầu: {len(state.academic_candidates)} candidates, max {self.max_papers}")

        count = 0
        skipped_no_url = 0
        skipped_error = 0

        for idx, doc in enumerate(state.academic_candidates):
            if count >= self.max_papers:
                break

            pdf_url = doc.metadata.get("pdf_url")
            html_url = doc.url

            content = None

            if pdf_url:
                print(f"  ↓ [{idx}] Xử lý PDF: {doc.title[:60]}...")
                content = self.pdf_client.download_and_parse(pdf_url, doc_id=f"paper_{idx}")
            elif html_url:
                print(f"  ↓ [{idx}] Xử lý HTML: {doc.title[:60]}...")
                content = self.html_client.download_and_parse(html_url, doc_id=f"paper_{idx}")

            if content:
                extracted.append(content)
                count += 1
                print(f"  ✓ [{idx}] Thành công")
            else:
                skipped_error += 1
                print(f"  ✗ [{idx}] Thất bại")

        print(f"[ContentExtractor] ✅ Kết thúc: trích xuất {count} nội dung")

        state.extracted_contents = extracted
        return state