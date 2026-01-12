from __future__ import annotations

import requests
from typing import List
from ..state import RetrievedDocument


class SemanticScholarClient:
    BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

    def search_papers(self, query: str, max_results: int = 50) -> List[RetrievedDocument]:
        params = {
            "query": query,
            "limit": max_results,
            "fields": "title,year,abstract,authors,url,venue,referenceCount,citationCount,externalIds"
        }
        resp = requests.get(self.BASE_URL, params=params)
        data = resp.json()

        docs: List[RetrievedDocument] = []
        for item in data.get("data", []):
            pdf_url = None
            external_ids = item.get("externalIds") or {}
            if "ArXiv" in external_ids:
                arxiv_id = external_ids["ArXiv"]
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"

            docs.append(
                RetrievedDocument(
                    source="semantic_scholar",
                    title=item.get("title"),
                    url=item.get("url"),
                    abstract=item.get("abstract"),
                    metadata={
                        "year": item.get("year"),
                        "citation_count": item.get("citationCount") or 0,
                        "doi": external_ids.get("DOI"),
                        "pdf_url": pdf_url,
                    },
                )
            )
        return docs
