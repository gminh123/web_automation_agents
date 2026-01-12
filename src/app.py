from __future__ import annotations

import argparse
from pathlib import Path

from .graph import ResearchGraph

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Multi-Agent Academic & News Research Assistant"
    )
    parser.add_argument(
        "query",
        type=str,
        nargs="*",
        help="Câu hỏi / chủ đề nghiên cứu (ví dụ: 'recent advances in diffusion models')",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="outputs/reports",
        help="Thư mục lưu báo cáo xuất ra",
    )

    args = parser.parse_args()
    query = " ".join(args.query).strip()

    if not query:
        print("❌ Vui lòng nhập query, ví dụ:")
        print("   python -m src.app \"recent advances in diffusion models\"")
        return

    # Đảm bảo thư mục output tồn tại
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)

    graph = ResearchGraph()
    state = graph.run(query=query)

    if state.error:
        print(f"❌ Đã xảy ra lỗi: {state.error}")
        return

    print("✅ Hoàn thành pipeline!")
    print("──────────────────────────────────────")
    print("TÓM TẮT:")
    print(state.synthesized_answer or "(chưa có nội dung)")
    print("──────────────────────────────────────")
    print("File xuất ra:")
    for k, v in state.export_paths.items():
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
