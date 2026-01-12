from __future__ import annotations

from typing import List
from ..state import SystemState, ExtractedContent, RetrievedDocument
from ..models.llm_client import LLMClient


class VietnameseSynthesizerAgent:
    """
    Agent chuyên biệt tổng hợp báo cáo phân tích tổng quát chủ đề tiếng Việt.
    
    Tính năng:
    - TỰ ĐỘNG phát hiện chủ đề từ bài báo (không cần biết trước)
    - Phân tích khái niệm chính của chủ đề
    - Phân tích ứng dụng thực tế
    - Hoạt động với BẤT KỲ chủ đề nào (AI, sinh học, kinh tế, v.v.)
    - Output: báo cáo Markdown tiếng Việt chi tiết, thực hành
    """
    
    def __init__(self, model_name: str = "gemma2:2b") -> None:
        self.llm = LLMClient(model_name=model_name)

    def _build_topic_summary(self, documents: List[RetrievedDocument]) -> str:
        """
        Xây dựng tóm tắt tổng quát về chủ đề từ các bài báo.
        """
        if not documents:
            return ""

        summary_parts = []
        summary_parts.append("📚 **TỔNG QUAN CÁC BÀI BÁO THAM KHẢO:**\n")
        
        summary_parts.append(f"- Tổng số bài báo tìm được: {len(documents)}")
        
        years = [doc.metadata.get('year') for doc in documents if doc.metadata.get('year')]
        if years:
            min_year = min(years)
            max_year = max(years)
            summary_parts.append(f"- Giai đoạn: {min_year} - {max_year}")
        
        sources = {}
        for doc in documents:
            source = doc.source.upper()
            sources[source] = sources.get(source, 0) + 1
        
        source_str = ", ".join([f"{k}: {v}" for k, v in sources.items()])
        summary_parts.append(f"- Nguồn: {source_str}")
        
        summary_parts.append("\n**CÁC BÀI BÁO CHÍNH:**\n")
        for idx, doc in enumerate(documents[:10], 1):
            summary_parts.append(f"{idx}. {doc.title}")
        
        return "\n".join(summary_parts)

    def _build_dynamic_analysis_prompt(self, state: SystemState) -> str:
        """
        Tạo prompt THÔNG MINH - tự động phân tích khái niệm và ứng dụng 
        cho BẤT KỲ CHỦNG ĐỀ NÀO mà không cần biết trước.
        """
        topic_summary = self._build_topic_summary(state.academic_candidates)
        
        # Xây dựng context từ extracted contents
        context_parts = []
        for idx, content in enumerate(state.extracted_contents[:5], 1):
            sections_text = []
            for section_name in ["abstract", "introduction", "methods", "results", "conclusion"]:
                section_text = content.sections.get(section_name, "").strip()
                if section_text and len(section_text) > 100:
                    sections_text.append(f"{section_name.upper()}: {section_text[:1000]}")
            
            if sections_text:
                context_parts.append(f"\n[Bài báo {idx}]\n" + "\n\n".join(sections_text))
        
        context = "\n".join(context_parts) if context_parts else ""

        # Prompt THÔNG MINH - tự động xác định chủ đề và phân tích
        prompt = f"""Bạn là một chuyên gia nghiên cứu thông minh.

HƯỚNG DẪN:
1. Đầu tiên, hãy xác định **CHỦNG ĐỀ CHÍNH** của các bài báo (ví dụ: AI, Sinh học, IoT, v.v.)
2. Sau đó, phân tích **KHÁI NIỆM CHÍNH** của chủ đề đó
3. Rồi phân tích **ỨNG DỤNG THỰC TẾ** trong cuộc sống/các ngành công nghiệp
4. Viết báo cáo **TOÀN DIỆN VÀ THỰC HÀNH**

⚠️ QUAN TRỌNG:
- Báo cáo phải hoạt động cho CHỦNG ĐỀ BẤT KỲ (không giới hạn cho RAG hay AI cụ thể)
- Giải thích để người bình thường hiểu được
- Tập trung vào "CÁI GÌ", "TẠI SAO", "DÙNG NHƯ THẾ NÀO"
- Sử dụng ví dụ CỤ THỂ, CÓ THẬT từ đời sống

**NỘI DUNG BÀO CÁO:**

# Báo Cáo Phân Tích: [TỰ ĐỘNG XÁC ĐỊNH TÊN CHỦNG ĐỀ]

## I. KHÁI NIỆM CHÍNH

### 1. Định Nghĩa & Các Khái Niệm Cơ Bản
- Chủ đề này là gì? (Định nghĩa rõ ràng)
- Lịch sử: Nó xuất hiện khi nào? Phát triển thế nào?
- Tại sao nó quan trọng ngày nay?

### 2. Các Thành Phần & Cách Thức Hoạt Động
- Cấu trúc chính gồm những gì?
- Các bộ phận hoạt động như thế nào?
- Nguyên lý cơ bản đằng sau

### 3. Các Loại/Phương Pháp/Cách Tiếp Cận
- Có bao nhiêu cách làm việc với chủ đề này?
- Sự khác nhau giữa chúng?
- Cái nào tốt hơn? Khi nào dùng?

### 4. Những Thách Thức & Giới Hạn Hiện Tại
- Vấn đề lý thuyết chưa giải quyết?
- Bottleneck kỹ thuật?
- Những rào cản còn tồn tại?

## II. ỨNG DỤNG THỰC TẾ

### 1. Ứng Dụng Hiện Tại - Sản Phẩm/Dịch Vụ Thực
**Ví dụ cụ thể 1:**
- Tên sản phẩm/dịch vụ: ...
- Công ty/tổ chức: ...
- Cách dùng: ...
- Kết quả: ... (con số, statistics nếu có)

**Ví dụ cụ thể 2:**
- (Tiếp tục với ví dụ khác)

### 2. Lợi Ích & Tác Động
- **Lợi ích kinh tế:** Tiết kiệm chi phí? Tăng doanh thu? Bao nhiêu %?
- **Lợi ích xã hội:** Cải thiện cuộc sống? Giáo dục? Sức khỏe?
- **Tác động ngành công nghiệp:** Thay đổi quy trình? Tạo việc làm?

### 3. Thách Thức Khi Triển Khai
- Vấn đề gặp phải (kỹ thuật, chi phí, v.v.)
- Yêu cầu về cơ sở hạ tầng
- Rào cản pháp lý, đạo đức, con người

### 4. Ứng Dụng Tiềm Năng Trong Tương Lai
- Có thể dùng ở đâu trong 5-10 năm tới?
- Những use case mới có thể xuất hiện?
- Xu hướng phát triển?

## III. TÓM TẮT & NHẬN XÉT

### Những Điểm Quan Trọng Cần Nhớ
- Top 3-5 insight chính
- Khuyến nghị cho người muốn tìm hiểu/áp dụng
- Hướng phát triển tiếp theo

---

**Tóm tắt bài báo:**
{topic_summary}

**Nội dung từ các bài báo:**
{context}

---

**YÊU CẦU ĐỊNH DẠNG:**
- Markdown rõ ràng (## ### bullet points)
- Tiếng Việt sạch, dễ hiểu, tránh jargon
- Độ dài: 3000-5000 từ (chi tiết)
- VÍ DỤ CỤ THỂ: Tên công ty thực, sản phẩm thực, con số thực
- TỰ ĐỘNG TÊN TIT LỀ: Dựa trên chủ đề bài báo phát hiện được
- Cân bằng lý thuyết (40%) và ứng dụng (60%)

**OUTPUT:** Báo cáo Markdown tiếng Việt, dễ hiểu, thực hành, phù hợp cho bất kỳ chủ đề nào.
"""
        return prompt

    def run(self, state: SystemState) -> SystemState:
        """
        Chạy agent để tạo báo cáo phân tích tổng quát tiếng Việt.
        """
        if not state.extracted_contents:
            error_msg = (
                "❌ Không có nội dung để tạo báo cáo phân tích. "
                "Hãy đảm bảo đã trích xuất thành công từ các bài báo."
            )
            print(f"[VietnameseSynthesizer] {error_msg}")
            state.debug_info["vietnamese_synthesizer"] = {"status": "failed", "reason": "no_contents"}
            return state

        print("\n[VietnameseSynthesizer] 🇻🇳 Bắt đầu tạo báo cáo phân tích tổng quát tiếng Việt...")
        print("[VietnameseSynthesizer] Tự động phát hiện chủ đề từ các bài báo...")
        
        prompt = self._build_dynamic_analysis_prompt(state)
        
        if not prompt:
            print("[VietnameseSynthesizer] ❌ Lỗi xây dựng prompt")
            state.debug_info["vietnamese_synthesizer"] = {"status": "failed", "reason": "prompt_error"}
            return state

        print("[VietnameseSynthesizer] Gọi LLM để tổng hợp...")
        vietnamese_report = self.llm.complete(prompt)
        
        state.debug_info["vietnamese_synthesizer"] = {
            "status": "completed",
            "docs_analyzed": len(state.academic_candidates),
            "docs_extracted": len(state.extracted_contents),
            "report_length": len(vietnamese_report),
            "report_type": "dynamic_topic_analysis"
        }
        
        state.debug_info["vietnamese_report"] = vietnamese_report
        
        print(f"[VietnameseSynthesizer] ✅ Hoàn tất. Độ dài báo cáo: {len(vietnamese_report)} ký tự\n")
        return state
