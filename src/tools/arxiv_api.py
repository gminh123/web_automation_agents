# src/tools/arxiv_api.py
from __future__ import annotations

import feedparser
from typing import List
from urllib.parse import quote_plus

from ..state import RetrievedDocument


class ArxivClient:
    BASE_URL = "http://export.arxiv.org/api/query"

    def search_papers(self, query: str, max_results: int = 50) -> List[RetrievedDocument]:
        # Encode query để tránh lỗi space / unicode
        encoded_query = quote_plus(query)

        url = (
            f"{self.BASE_URL}?search_query=all:{encoded_query}"
            f"&start=0&max_results={max_results}"
        )

        feed = feedparser.parse(url)
        docs: List[RetrievedDocument] = []

        for entry in feed.entries:
            pdf_url = None
            for link in entry.links:
                if link.rel == "alternate":
                    continue
                if "pdf" in getattr(link, "type", "") or "pdf" in link.href:
                    pdf_url = link.href

            # Nếu không tìm thấy PDF từ links, tạo từ arXiv ID
            if not pdf_url and hasattr(entry, 'id'):
                arxiv_id = entry.id.split('/')[-1]
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"

            docs.append(
                RetrievedDocument(
                    source="arxiv",
                    title=entry.title,
                    url=entry.link,
                    abstract=entry.summary,
                    metadata={
                        "published": getattr(entry, "published", None),
                        "pdf_url": pdf_url,
                    },
                )
            )

        return docs
