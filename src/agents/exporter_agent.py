from ..exporters.markdown_exporter import MarkdownExporter
from ..exporters.json_exporter import JSONExporter
from ..exporters.pdf_exporter import PDFExporter
from pathlib import Path
from ..state import SystemState

class ExporterAgent:
    def __init__(self, output_dir: str = "outputs/reports") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.md_exporter = MarkdownExporter(self.output_dir)
        self.json_exporter = JSONExporter(self.output_dir)
        self.pdf_exporter = PDFExporter(self.output_dir)

    def run(self, state: SystemState) -> SystemState:
        if not state.synthesized_answer:
            return state

        print("\n[ExporterAgent] 📤 Bắt đầu xuất file báo cáo...")

        md_path = self.md_exporter.export(state)
        json_path = self.json_exporter.export(state)
        pdf_path = self.pdf_exporter.export(state)

        state.export_paths["markdown"] = str(md_path)
        state.export_paths["json"] = str(json_path)
        state.export_paths["pdf"] = str(pdf_path)

        # Xuất báo cáo tiếng Việt nếu có
        vietnamese_report = state.debug_info.get("vietnamese_report")
        if vietnamese_report:
            vn_path = self.md_exporter.export_vietnamese_report(state)
            if vn_path:
                state.export_paths["vietnamese_report"] = str(vn_path)
                print(f"[ExporterAgent] ✅ Báo cáo tiếng Việt: {vn_path}")

        state.debug_info["exporter"] = {
            "output_dir": str(self.output_dir),
            "files": state.export_paths,
        }
        
        print(f"[ExporterAgent] ✅ Hoàn tất xuất file\n")
        return state
