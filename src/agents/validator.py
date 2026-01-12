from __future__ import annotations

from ..state import SystemState
from ..models.llm_client import LLMClient


VALIDATOR_PROMPT = """
You are a fact-checking assistant.

Given the following answer (which was generated from a set of academic papers and/or news articles), 
your job is to:

1. Identify any parts that appear speculative, overly strong, or not clearly supported by typical scientific or journalistic standards.
2. Gently soften or qualify these statements.
3. At the end, add a short section:

   "Confidence:
    - Overall confidence: [LOW/MEDIUM/HIGH]
    - Notes: ..."

Here is the answer to review:

{answer}
"""


class ValidatorAgent:
    """
    Agent kiểm tra cơ bản tính hợp lý của câu trả lời và thêm phần Confidence.
    """

    def __init__(self, model_name: str = "gemma2:2b") -> None:
        self.llm = LLMClient(model_name=model_name)

    def run(self, state: SystemState) -> SystemState:
        if not state.synthesized_answer:
            return state

        prompt = VALIDATOR_PROMPT.format(answer=state.synthesized_answer)
        improved_answer = self.llm.complete(prompt)
        state.synthesized_answer = improved_answer

        state.debug_info["validator"] = {"status": "validated"}
        return state
