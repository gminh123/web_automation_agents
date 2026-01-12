# src/exporters/__init__.py
"""
Các exporter chịu trách nhiệm chuyển SystemState thành:
- Markdown report
- JSON (structured data)
- (Tùy chọn) PDF report

Mỗi exporter:
- Nhận SystemState
- Xuất file vào output_dir
- Trả về Path tới file đã tạo
"""
