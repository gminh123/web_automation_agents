from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class IntentType(str, Enum):
    ACADEMIC_SEARCH = "academic_search"
    NEWS_SEARCH = "news_search"
    MIXED_RESEARCH = "mixed_research"
    GENERAL_QUESTION = "general_question"
    UNKNOWN = "unknown"


@dataclass
class RetrievedDocument:
    """Đại diện cho 1 tài liệu đã tìm được (paper, news, v.v.)."""
    source: str                     # "arxiv", "semantic_scholar", "crossref", "news"
    title: str
    url: Optional[str] = None
    abstract: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExtractedContent:
    """Nội dung đã được trích xuất rõ ràng từ PDF/HTML."""
    doc_id: str
    source: str                     # "pdf", "html"
    sections: Dict[str, str] = field(default_factory=dict)
    raw_text: str = ""


@dataclass
class SystemState:
    """State chia sẻ giữa các agent trong toàn bộ pipeline."""
    query: str
    intent: IntentType = IntentType.UNKNOWN

    academic_candidates: List[RetrievedDocument] = field(default_factory=list)
    news_candidates: List[RetrievedDocument] = field(default_factory=list)

    extracted_contents: List[ExtractedContent] = field(default_factory=list)

    synthesized_answer: Optional[str] = None
    export_paths: Dict[str, str] = field(default_factory=dict)

    debug_info: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
