from __future__ import annotations
from pathlib import Path
from datetime import datetime
import json
import re

from ..state import SystemState, RetrievedDocument, ExtractedContent


class JSONExporter:
    """
    Xuất SystemState ra JSON:
    - query, intent
    - danh sách academic/news candidates (rút gọn)
    - extracted_contents (chỉ id + sections)
    - synthesized_answer
    """

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def _slugify(self, text: str, max_len: int = 60) -> str:
        text = text.strip().lower()
        text = re.sub(r"[^a-z0-9]+", "-", text)
        text = re.sub(r"-+", "-", text).strip("-")
        return text[:max_len] or "report"

    def _doc_to_dict(self, d: RetrievedDocument) -> dict:
        return {
            "source": d.source,
            "title": d.title,
            "url": d.url,
            "abstract": d.abstract,
            "metadata": d.metadata,
        }

    def _content_to_dict(self, c: ExtractedContent) -> dict:
        return {
            "doc_id": c.doc_id,
            "source": c.source,
            "sections": c.sections,
        }

    def export(self, state: SystemState) -> Path:
        slug = self._slugify(state.query or "research-report")
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{ts}-{slug}.json"
        path = self.output_dir / filename

        payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "query": state.query,
            "intent": state.intent.value if state.intent else None,
            "academic_candidates": [self._doc_to_dict(d) for d in state.academic_candidates],
            "news_candidates": [self._doc_to_dict(d) for d in state.news_candidates],
            "extracted_contents": [self._content_to_dict(c) for c in state.extracted_contents],
            "answer": state.synthesized_answer,
            "debug_info": state.debug_info,
        }

        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
