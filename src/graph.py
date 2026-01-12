# src/graph.py
from __future__ import annotations

from typing import Optional

from .state import SystemState, IntentType
from .agents.intent_agent import IntentAgent
from .agents.academic_searcher import AcademicSearcherAgent
from .agents.news_searcher import NewsSearcherAgent
from .agents.content_extractor import ContentExtractorAgent
from .agents.synthesizer import SynthesizerAgent
from .agents.vietnamese_synthesizer import VietnameseSynthesizerAgent
from .agents.validator import ValidatorAgent
from .agents.exporter_agent import ExporterAgent


class ResearchGraph:
    """
    Lớp này điều phối toàn bộ workflow:
    - Intent → Search → Extract → Synthesize → Validate → Export
    """

    def __init__(self) -> None:
        self.intent_agent = IntentAgent()
        self.academic_searcher = AcademicSearcherAgent()
        self.news_searcher = NewsSearcherAgent()
        self.content_extractor = ContentExtractorAgent()
        self.synthesizer = SynthesizerAgent()
        self.vietnamese_synthesizer = VietnameseSynthesizerAgent()
        self.validator = ValidatorAgent()
        self.exporter = ExporterAgent()

    def run(self, query: str) -> SystemState:
        state = SystemState(query=query)

        # 1. Intent
        state = self.intent_agent.run(state)

        # 2. Search phase
        if state.intent in (IntentType.ACADEMIC_SEARCH, IntentType.MIXED_RESEARCH, IntentType.GENERAL_QUESTION):
            state = self.academic_searcher.run(state)

        if state.intent in (IntentType.NEWS_SEARCH, IntentType.MIXED_RESEARCH):
            state = self.news_searcher.run(state)

        # 3. Extraction phase
        state = self.content_extractor.run(state)

        # 4. Synthesis
        state = self.synthesizer.run(state)

        # 4b. Vietnamese Report Synthesis (NEW!)
        state = self.vietnamese_synthesizer.run(state)

        # 5. Validation
        state = self.validator.run(state)

        # 6. Export
        state = self.exporter.run(state)

        return state
