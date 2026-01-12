from __future__ import annotations

import os
import requests
from typing import List
from ..state import RetrievedDocument


class NewsSearchClient:
    BASE_URL = "https://google.serper.dev/news"

    def __init__(self):
        self.api_key = os.getenv("SERPER_API_KEY")
        if not self.api_key:
            raise ValueError("Missing SERPER_API_KEY in environment")

    def search_news(self, query: str, max_results: int = 10) -> List[RetrievedDocument]:
        headers = {"X-API-KEY": self.api_key}
        payload = {"q": query, "num": max_results}

        resp = requests.post(self.BASE_URL, json=payload, headers=headers)
        data = resp.json()

        docs: List[RetrievedDocument] = []
        for item in data.get("news", []):
            docs.append(
                RetrievedDocument(
                    source="news",
                    title=item.get("title"),
                    url=item.get("link"),
                    metadata={
                        "source": item.get("source"),
                        "date": item.get("date"),
                    },
                )
            )
        return docs
