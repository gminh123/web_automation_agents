from __future__ import annotations

from typing import List

from ..state import SystemState, ExtractedContent
from ..tools.pdf_tools import PDFDownloadAndParseClient


class PDFExtractorAgent:
    """
    Agent tải và trích xuất nội dung từ PDF (papers).
    - Chỉ xử lý những candidate có pdf_url trong metadata
    - Dùng pdf_tools để:
        + tải PDF
        + tách text
        + heuristics tách Abstract / Introduction / Methods / Results / Conclusion
    """

    def __init__(self, max_papers: int = 5) -> None:
        self.pdf_client = PDFDownloadAndParseClient()
        self.max_papers = max_papers

    def run(self, state: SystemState) -> SystemState:
        extracted: List[ExtractedContent] = list(state.extracted_contents)

        print(f"\n[PDFExtractor] Bắt đầu: {len(state.academic_candidates)} candidates, max {self.max_papers}")

        count = 0
        skipped_no_url = 0
        skipped_error = 0
        
        for idx, doc in enumerate(state.academic_candidates):
            if count >= self.max_papers:
                break

            pdf_url = doc.metadata.get("pdf_url") or doc.metadata.get("url_pdf")
            if not pdf_url:
                skipped_no_url += 1
                print(f"  ⊘ [{idx}] {doc.title[:60]}: không có PDF URL")
                continue

            print(f"  ↓ [{idx}] Xử lý: {doc.title[:60]}...")
            content = self.pdf_client.download_and_parse(pdf_url, doc_id=f"paper_{idx}")
            
            if content:
                extracted.append(content)
                count += 1
                print(f"  ✓ [{idx}] Thành công")
            else:
                skipped_error += 1
                print(f"  ✗ [{idx}] Thất bại")

        state.extracted_contents = extracted
        state.debug_info["pdf_extractor"] = {
            "input_papers": len(state.academic_candidates),
            "attempted": min(len(state.academic_candidates), self.max_papers),
            "extracted_count": count,
            "skipped_no_url": skipped_no_url,
            "skipped_error": skipped_error,
        }
        print(f"[PDFExtractor] ✅ Kết thúc: trích xuất {count} PDF\n")
        return state
