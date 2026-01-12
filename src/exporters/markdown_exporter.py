from __future__ import annotations
from pathlib import Path
from datetime import datetime
import re
from ..state import SystemState


class MarkdownExporter:
    """
    Xuất báo cáo ở dạng Markdown.

    Cấu trúc:
    - Tiêu đề = query
    - Metadata: thời gian, số tài liệu, intent
    - Nội dung = synthesized_answer
    """

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def _slugify(self, text: str, max_len: int = 60) -> str:
        text = text.strip().lower()
        text = re.sub(r"[^a-z0-9]+", "-", text)
        text = re.sub(r"-+", "-", text).strip("-")
        return text[:max_len] or "report"

    def export(self, state: SystemState) -> Path:
        if not state.synthesized_answer:
            raise ValueError("Không có synthesized_answer để xuất Markdown")

        slug = self._slugify(state.query or "research-report")
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{ts}-{slug}.md"
        path = self.output_dir / filename

        intent = state.intent.value if state.intent else "unknown"
        academic_count = len(state.academic_candidates)
        news_count = len(state.news_candidates)

        header = [
            f"# Research Report: {state.query}",
            "",
            f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
            f"- Intent: `{intent}`",
            f"- Academic candidates: {academic_count}",
            f"- News candidates: {news_count}",
            "",
            "---",
            "",
        ]

        content = "\n".join(header) + (state.synthesized_answer or "")
        path.write_text(content, encoding="utf-8")
        return path

    def export_vietnamese_report(self, state: SystemState) -> Path:
        """
        Xuất báo cáo chi tiết tiếng Việt từ Vietnamese Synthesizer.
        """
        vietnamese_report = state.debug_info.get("vietnamese_report")
        
        if not vietnamese_report:
            print("[MarkdownExporter] ⚠️ Không có báo cáo tiếng Việt để xuất")
            return None

        slug = self._slugify(state.query or "research-report")
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{ts}-{slug}-VN-REPORT.md"
        path = self.output_dir / filename

        intent = state.intent.value if state.intent else "unknown"
        academic_count = len(state.academic_candidates)
        extracted_count = len(state.extracted_contents)

        # Header với thông tin metadata
        header = [
            f"# 📊 Báo Cáo Nghiên Cứu Chi Tiết: {state.query}",
            "",
            "## Thông Tin Báo Cáo",
            f"- **Thời gian tạo:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"- **Loại tìm kiếm:** {intent}",
            f"- **Số bài báo tìm được:** {academic_count}",
            f"- **Số bài báo phân tích:** {extracted_count}",
            "",
            "---",
            "",
        ]

        # Nội dung báo cáo tiếng Việt
        content = "\n".join(header) + vietnamese_report
        
        # Thêm phần tham khảo
        references = self._build_references(state)
        if references:
            content += "\n\n---\n\n" + references

        path.write_text(content, encoding="utf-8")
        print(f"[MarkdownExporter] ✅ Xuất báo cáo tiếng Việt: {path}")
        return path

    def _build_references(self, state: SystemState) -> str:
        """
        Xây dựng phần tham khảo từ các bài báo.
        """
        if not state.academic_candidates:
            return ""

        refs = ["## 📚 Tài Liệu Tham Khảo\n"]
        
        for idx, doc in enumerate(state.academic_candidates[:len(state.extracted_contents)], 1):
            ref_line = f"{idx}. **{doc.title}**"
            if doc.url:
                ref_line += f" - [{doc.url}]({doc.url})"
            if doc.metadata.get('year'):
                ref_line += f" ({doc.metadata.get('year')})"
            refs.append(ref_line)

        return "\n".join(refs)
