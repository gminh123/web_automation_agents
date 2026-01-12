from __future__ import annotations

from typing import Optional
from ..state import SystemState, IntentType
from ..models.llm_client import LLMClient


class IntentAgent:
    """
    Agent phân loại Intent của user:
    - ACADEMIC_SEARCH
    - NEWS_SEARCH
    - MIXED_RESEARCH

    Dùng mô hình local qua Ollama (LLMClient).
    """

    def __init__(self, model_name: str = "gemma2:2b") -> None:
        self.llm = LLMClient(model_name=model_name)

    def classify_intent_rule_based(self, query: str) -> IntentType:
        """
        Rule-based fallback (trường hợp LLM gặp sự cố):
        """
        q_lower = query.lower()

        if any(k in q_lower for k in ["paper", "research", "arxiv", "doi", "study", "scientific"]):
            return IntentType.ACADEMIC_SEARCH

        if any(k in q_lower for k in ["news", "article", "báo chí", "tin tức"]):
            return IntentType.NEWS_SEARCH

        if any(k in q_lower for k in ["combine", "both", "mixed", "tổng hợp", "kết hợp"]):
            return IntentType.MIXED_RESEARCH

        return IntentType.ACADEMIC_SEARCH

    def classify_intent(self, query: str) -> IntentType:
        """
        Gọi LLM qua Ollama để phân loại intent.
        Nếu lỗi → fallback về rule-based.
        """

        prompt = f"""
You are an intent classification assistant.
Classify the user's query into EXACTLY one of the following:

- ACADEMIC_SEARCH → when user wants papers, research, scientific analysis.
- NEWS_SEARCH → when user wants news, journalism, recent events.
- MIXED_RESEARCH → when user wants a combination of papers and news.

User query:
\"\"\"{query}\"\"\"

Return ONLY one word: ACADEMIC_SEARCH, NEWS_SEARCH, or MIXED_RESEARCH.
"""

        result = self.llm.complete(prompt).strip().upper()

        if "ACADEMIC" in result:
            return IntentType.ACADEMIC_SEARCH
        if "NEWS" in result:
            return IntentType.NEWS_SEARCH
        if "MIXED" in result:
            return IntentType.MIXED_RESEARCH

        # fallback
        return self.classify_intent_rule_based(query)

    def run(self, state: SystemState) -> SystemState:
        intent = self.classify_intent(state.query)
        state.intent = intent

        state.debug_info["intent_agent"] = {"intent": intent.value}
        return state
