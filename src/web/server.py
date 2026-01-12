from __future__ import annotations

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import sys
import os

# Đảm bảo import được src.*
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ..graph import ResearchGraph

app = FastAPI(title="Research Agent Web UI")

BASE_DIR = Path(__file__).resolve().parent  # src/web
PROJECT_ROOT = BASE_DIR.parent.parent       # thư mục gốc project

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Serve static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Khởi tạo flow graph
research_graph = ResearchGraph()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "answer": None,
            "debug": None,
            "query": "",
            "exports": None,
        }
    )


@app.post("/query", response_class=HTMLResponse)
async def query(request: Request, user_query: str = Form(...)):
    """Nhận câu hỏi từ form và chạy hệ thống multi-agent."""
    state = research_graph.run(user_query)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "answer": state.synthesized_answer,
            "debug": state.debug_info,
            "query": user_query,
            "exports": state.export_paths,
            "papers": [
                {
                    "title": doc.title,
                    "url": doc.url,
                    "source": doc.source,
                    "abstract": doc.abstract[:200] + "..." if doc.abstract and len(doc.abstract) > 200 else doc.abstract,
                }
                for doc in state.academic_candidates[:10]  # Hiển thị top 10
            ],
        }
    )


@app.get("/download")
async def download_file(path: str):
    """
    Tải file đã sinh ra từ server.
    Ví dụ: /download?path=outputs/reports/xxx.md
    """
    # Chuẩn hoá path tương đối
    rel_path = path.replace("\\", "/")  # phòng trường hợp có backslash từ Windows
    file_path = (PROJECT_ROOT / rel_path).resolve()

    # Chặn truy cập ra ngoài project root (an toàn)
    if not str(file_path).startswith(str(PROJECT_ROOT)):
        raise HTTPException(status_code=400, detail="Invalid file path")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(file_path, filename=file_path.name)


# Entry để chạy uvicorn server
def start():
    import uvicorn
    uvicorn.run("src.web.server:app", host="0.0.0.0", port=8000, reload=True)
