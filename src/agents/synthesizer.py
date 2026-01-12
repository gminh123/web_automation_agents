from __future__ import annotations

from typing import List

from ..state import SystemState, ExtractedContent, IntentType
from ..models.llm_client import LLMClient

import requests
print(">>> TEST inside server:", requests.get("http://127.0.0.1:11434").status_code)

class SynthesizerAgent:
    """
    Agent dùng LLM để:
    - Tóm tắt kết quả nghiên cứu
    - Nếu nhiều paper → tạo mini literature review
    - Nếu có cả news + paper → tạo báo cáo kết hợp
    """ 
    def __init__(self, model_name: str = "gemma2:2b") -> None:
        self.llm = LLMClient(model_name=model_name)

    def _build_context_preview(self, contents: List[ExtractedContent], max_docs: int = 5) -> str:
        """
        Xây dựng context từ extracted contents.
        Tăng max_docs lên 15 và độ dài text lên 3000 ký tự.
        """
        previews: List[str] = []
        
        print(f"\n[Synthesizer] Chuẩn bị context từ {len(contents)} tài liệu")
        
        for idx, c in enumerate(contents[:max_docs]):
            # Ưu tiên lấy nội dung nhiều nhất từ các section
            parts = []
            
            # Thứ tự ưu tiên: abstract → introduction → main section
            for section_name in ["abstract", "introduction", "main", "methods", "results", "conclusion"]:
                section_text = c.sections.get(section_name, "").strip()
                if section_text:
                    parts.append(f"[{section_name.upper()}] {section_text[:5000]}")
                    if len("\n".join(parts)) > 8000:
                        break
            
            # Nếu không có section nào, lấy raw_text
            if not parts:
                parts.append(c.raw_text[:2500])
            
            combined_text = "\n".join(parts)
            
            if combined_text.strip():
                preview = f"\n{'='*80}\n[{c.doc_id}] ({c.source})\n{'='*80}\n{combined_text}\n"
                previews.append(preview)
                print(f"  ✓ {c.doc_id}: {len(combined_text)} ký tự")
            else:
                print(f"  ✗ {c.doc_id}: không có nội dung")
        
        context = "\n\n".join(previews)
        print(f"\n[Synthesizer] Tổng context: {len(context)} ký tự\n")
        return context

    def _build_prompt(self, state: SystemState) -> str:
        ctx = self._build_context_preview(state.extracted_contents)

        if not ctx or len(ctx.strip()) < 100:
            print("[Synthesizer] ⚠️ WARNING: Context quá ngắn hoặc rỗng!")
            return None

        mode = "ACADEMIC"
        if state.intent == IntentType.NEWS_SEARCH:
            mode = "NEWS"
        elif state.intent == IntentType.MIXED_RESEARCH:
            mode = "MIXED"

        base_instruction = {
            "ACADEMIC": (
                "You are an expert academic research analyst. Analyze and synthesize the provided papers in detail.\n"
                "- Carefully read and analyze each paper's content, methods, findings, and conclusions.\n"
                "- Identify common themes, key research problems, methodologies, and results across the papers.\n"
                "- Highlight agreements, disagreements, and gaps in the literature.\n"
                "- Provide a detailed synthesis that summarizes the collective insights from these specific papers.\n"
                "- Do not create new content; base your analysis solely on the provided excerpts.\n"
                "- Structure the response with clear sections: Overview, Key Findings, Methodologies, Implications, and Future Directions.\n"
            ),
            "NEWS": (
                "You are a news analyst. Summarize the main events, their context, and implications.\n"
            ),
            "MIXED": (
                "You are an expert that combines academic research with real-world news.\n"
                "- Summarize the main research insights.\n"
                "- Explain how they relate to recent news or real-world events.\n"
                "- Highlight alignment or discrepancies between research and practice.\n"
            ),
        }[mode]

        prompt = (
            f"{base_instruction}\n\n"
            f"User query: {state.query}\n\n"
            "Below are excerpts from papers and/or news articles:\n"
            f"{ctx}\n\n"
            "Now produce a well-structured answer with headings and bullet points where appropriate.\n"
            "Ensure the answer is directly related to the user's query.\n"
            "Write clearly and avoid speculation beyond the given context."
        )
        return prompt

    def run(self, state: SystemState) -> SystemState:
        if not state.extracted_contents:
            error_msg = (
                "❌ Không trích xuất được nội dung chi tiết nào từ tài liệu. "
                "Kiểm tra:\n"
                "- Có tài liệu nào được tìm thấy không? (academic_candidates, news_candidates)\n"
                "- PDF/HTML có tải được không?\n"
                "- Nội dung có phù hợp không?"
            )
            print(f"[Synthesizer] {error_msg}")
            state.synthesized_answer = error_msg
            return state

        prompt = self._build_prompt(state)
        
        if prompt is None:
            error_msg = "❌ Context để tổng hợp không đủ (quá ngắn). Hãy thử với query khác."
            print(f"[Synthesizer] {error_msg}")
            state.synthesized_answer = error_msg
            return state

        print("[Synthesizer] Gọi LLM để tổng hợp...")
        answer = self.llm.complete(prompt)
        state.synthesized_answer = answer

        state.debug_info["synthesizer"] = {
            "used_docs": len(state.extracted_contents),
            "intent_mode": state.intent.value,
            "context_length": len(prompt),
        }
        print("[Synthesizer] ✅ Tổng hợp hoàn tất\n")
        return state
