from __future__ import annotations

from typing import List

from ..state import SystemState, RetrievedDocument
from ..tools.news_api import NewsSearchClient


class NewsSearcherAgent:
    """
    Agent tìm các bài báo / news article từ nguồn uy tín.
    """

    def __init__(self) -> None:
        self.client = NewsSearchClient()

    def run(self, state: SystemState) -> SystemState:
        query = state.query
        news_docs: List[RetrievedDocument] = self.client.search_news(query)

        state.news_candidates = news_docs
        state.debug_info["news_searcher"] = {
            "count": len(news_docs),
        }
        return state
