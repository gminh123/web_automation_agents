from __future__ import annotations
from pathlib import Path
from fpdf import FPDF
import re
from ..state import SystemState


class PDFExporter:
    """
    Xuất báo cáo sang PDF sử dụng thư viện FPDF.
    """

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def export(self, state: SystemState) -> Path:
        # Tạo tên file dựa trên timestamp và query
        timestamp = state.timestamp.strftime("%Y%m%d-%H%M%S")
        query_slug = re.sub(r'[^\w\-]', '-', state.query.replace(" ", "-").replace("/", "-"))[:50]
        filename = f"{timestamp}-{query_slug}-REPORT.pdf"
        pdf_path = self.output_dir / filename

        # Tạo PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        # Tiêu đề
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="Research Report", ln=True, align='C')
        pdf.ln(10)

        # Query
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt=f"Query: {state.query}", ln=True)
        pdf.ln(5)

        # Nội dung tổng hợp
        pdf.set_font("Arial", size=12)
        if state.synthesized_answer:
            pdf.multi_cell(0, 10, txt=state.synthesized_answer)
        else:
            pdf.cell(200, 10, txt="(No synthesized answer available)", ln=True)

        pdf.ln(10)

        # Thêm thông tin debug nếu có
        if state.debug_info:
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="Additional Information:", ln=True)
            pdf.set_font("Arial", size=10)
            for key, value in state.debug_info.items():
                if isinstance(value, str) and len(value) < 500:  # Giới hạn độ dài
                    pdf.multi_cell(0, 8, txt=f"{key}: {value}")
                pdf.ln(2)

        # Lưu file
        pdf.output(str(pdf_path))

        return pdf_path
