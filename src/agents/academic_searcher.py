from __future__ import annotations

from typing import List, Dict, Tuple

from ..state import SystemState, RetrievedDocument
from ..tools.arxiv_api import ArxivClient
from ..tools.semantic_scholar_api import SemanticScholarClient
from ..tools.crossref_api import CrossrefClient


class AcademicSearcherAgent:
    """
    Agent tìm các bài báo khoa học (papers) từ nhiều nguồn:
    - ArXiv
    - Semantic Scholar
    - CrossRef

    Sau đó:
    - Gộp kết quả
    - Loại trùng dựa trên DOI / title
    - Ranking ưu tiên: citations, năm xuất bản gần, relevance score (nếu có)
    """

    def __init__(self, max_results: int = 50) -> None:
        self.arxiv = ArxivClient()
        self.semantic_scholar = SemanticScholarClient()
        self.crossref = CrossrefClient()
        self.max_results = max_results  # Lấy 50 mỗi nguồn, selected 50

    def _deduplicate(self, docs: List[RetrievedDocument]) -> List[RetrievedDocument]:
        """Loại trùng theo DOI hoặc (title lower-case)."""
        seen_doi: Dict[str, RetrievedDocument] = {}
        seen_title: Dict[str, RetrievedDocument] = {}

        for d in docs:
            doi = (d.metadata.get("doi") or "").lower()
            title_key = (d.title or "").strip().lower()

            if doi:
                if doi not in seen_doi:
                    seen_doi[doi] = d
            elif title_key:
                if title_key not in seen_title:
                    seen_title[title_key] = d

        # gộp cả 2 map
        merged: List[RetrievedDocument] = list(seen_doi.values()) + [
            v for k, v in seen_title.items() if not v.metadata.get("doi")
        ]
        return merged

    def _score(self, d: RetrievedDocument) -> float:
        """
        Tính điểm ranking cho mỗi doc.
        Ưu tiên:
        - citations (nếu có)
        - năm xuất bản (mới hơn tốt hơn)
        - nguồn (S2/ArXiv có thể ưu tiên hơn CrossRef metadata trần)
        """
        citations = float(d.metadata.get("citation_count") or 0)
        year = float(d.metadata.get("year") or 0)
        relevance = float(d.metadata.get("relevance_score") or 0)

        base = 0.0
        # nguồn ưu tiên một chút
        source = d.source.lower()
        if "arxiv" in source:
            base += 4.0  # Ưu tiên ArXiv cao nhất
        elif "semantic" in source:
            base += 2.0  # Semantic Scholar trung bình
        elif "crossref" in source:
            base += 1.0  # CrossRef thấp nhất

        # trọng số
        score = base + 0.01 * citations + 0.001 * year + relevance
        return score

    def run(self, state: SystemState) -> SystemState:
        query = state.query

        arxiv_docs: List[RetrievedDocument] = self.arxiv.search_papers(query, max_results=self.max_results)
        s2_docs: List[RetrievedDocument] = self.semantic_scholar.search_papers(query, max_results=self.max_results)
        crossref_docs: List[RetrievedDocument] = self.crossref.search_papers(query, max_results=self.max_results)

        combined = arxiv_docs + s2_docs + crossref_docs
        deduped = self._deduplicate(combined)

        # Ranking
        scored: List[Tuple[float, RetrievedDocument]] = [
            (self._score(d), d) for d in deduped
        ]
        scored.sort(key=lambda x: x[0], reverse=True)

        top_docs = [d for _, d in scored[: self.max_results]]

        state.academic_candidates = top_docs
        state.debug_info["academic_searcher"] = {
            "arxiv_count": len(arxiv_docs),
            "semantic_scholar_count": len(s2_docs),
            "crossref_count": len(crossref_docs),
            "after_dedup": len(deduped),
            "selected": len(top_docs),
        }
        return state
