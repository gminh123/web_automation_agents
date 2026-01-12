from __future__ import annotations

from typing import List

from ..state import SystemState, ExtractedContent
from ..tools.html_tools import HTMLDownloadAndParseClient


class HTMLExtractorAgent:
    """
    Agent tải và trích xuất nội dung từ news / articles HTML.
    - Dùng readable-like algorithm trong html_tools
    - Lấy title, main content, publish date nếu có
    """

    def __init__(self, max_articles: int = 10) -> None:
        self.html_client = HTMLDownloadAndParseClient()
        self.max_articles = max_articles

    def run(self, state: SystemState) -> SystemState:
        extracted: List[ExtractedContent] = list(state.extracted_contents)

        print(f"\n[HTMLExtractor] Bắt đầu: {len(state.news_candidates)} candidates, max {self.max_articles}")

        count = 0
        skipped_no_url = 0
        skipped_error = 0
        
        for idx, doc in enumerate(state.news_candidates):
            if count >= self.max_articles:
                break

            if not doc.url:
                skipped_no_url += 1
                print(f"  ⊘ [{idx}] {doc.title[:60]}: không có URL")
                continue

            print(f"  ↓ [{idx}] Xử lý: {doc.title[:60]}...")
            content = self.html_client.download_and_parse(doc.url, doc_id=f"news_{idx}")
            
            if content:
                extracted.append(content)
                count += 1
                print(f"  ✓ [{idx}] Thành công")
            else:
                skipped_error += 1
                print(f"  ✗ [{idx}] Thất bại")

        state.extracted_contents = extracted
        state.debug_info["html_extractor"] = {
            "input_news": len(state.news_candidates),
            "attempted": min(len(state.news_candidates), self.max_articles),
            "extracted_count": count,
            "skipped_no_url": skipped_no_url,
            "skipped_error": skipped_error,
        }
        print(f"[HTMLExtractor] ✅ Kết thúc: trích xuất {count} articles\n")
        return state
