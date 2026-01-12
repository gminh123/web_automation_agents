from __future__ import annotations

import requests
from typing import List
from ..state import RetrievedDocument


class CrossrefClient:
    BASE_URL = "https://api.crossref.org/works"

    def search_papers(self, query: str, max_results: int = 50) -> List[RetrievedDocument]:
        params = {"query": query, "rows": max_results}
        resp = requests.get(self.BASE_URL, params=params)
        data = resp.json()

        items = data.get("message", {}).get("items", [])
        docs: List[RetrievedDocument] = []

        for item in items:
            title = item.get("title", [""])[0]
            doi = item.get("DOI")
            year = None

            if "published-print" in item:
                year = item["published-print"]["date-parts"][0][0]

            pdf_url = None
            # Nếu DOI có ArXiv prefix, tạo PDF URL
            if doi and doi.startswith("10.48550/arXiv."):
                arxiv_id = doi.split("10.48550/arXiv.")[-1]
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"

            docs.append(
                RetrievedDocument(
                    source="crossref",
                    title=title,
                    url=f"https://doi.org/{doi}" if doi else None,
                    metadata={
                        "doi": doi,
                        "year": year,
                        "pdf_url": pdf_url,
                    },
                )
            )
        return docs
