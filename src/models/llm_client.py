from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

# ÉP load đúng file .env ở thư mục gốc project
PROJECT_ROOT = Path(__file__).resolve().parents[2]
env_path = PROJECT_ROOT / ".env"
load_dotenv(env_path)


class LLMClient:
    """
    LLM client dùng Ollama (local) qua endpoint /api/generate.
    """

    def __init__(self, model_name: Optional[str] = None) -> None:
        # Dùng 127.0.0.1 cho chắc trên Windows
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
        # Tên model, ví dụ: gemma2:2b, gemma3:1b
        self.model_name = model_name or os.getenv("OLLAMA_MODEL", "gemma2:2b")

        print(">>> LLMClient __init__")
        print(">>>   base_url =", self.base_url)
        print(">>>   model_name =", self.model_name)

    def complete(self, prompt: str, temperature: float = 0.3) -> str:
        """
        Gửi prompt tới Ollama /api/generate và nhận lại 1 string.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "options": {
                "temperature": temperature,
            },
            "stream": False,
        }

        print(">>> LLMClient.complete() CALLED via FastAPI")
        print(">>>   POST", url)

        try:
            resp = requests.post(url, json=payload, timeout=120)
            print(">>>   HTTP status:", resp.status_code)

            # Nếu HTTP code != 200 → in chi tiết rồi trả lỗi rõ ràng
            resp.raise_for_status()

            data = resp.json()
            content = (data.get("response") or "").strip()

            if not content:
                print(">>>   WARNING: response field empty or missing")
                return "⚠️ Ollama trả về rỗng hoặc không có trường 'response'."

            return content

        except requests.exceptions.RequestException as e:
            # In lỗi chi tiết ra console để debug
            print(f"⚠️ Lỗi khi gọi Ollama tại {url}: {repr(e)}")

            # Trả về msg chi tiết hơn thay vì câu chung chung
            return (
                "⚠️ Lỗi khi gọi Ollama.\n"
                f"Chi tiết nội bộ: {repr(e)}\n"
                "Hãy kiểm tra xem Ollama server có đang chạy, model có tồn tại "
                "và OLLAMA_BASE_URL có đúng (http://127.0.0.1:11434) hay không."
            )
        except Exception as e:
            print("⚠️ Lỗi không xác định trong LLMClient.complete():", repr(e))
            return f"⚠️ Có lỗi không xác định khi gọi LLM (Ollama): {repr(e)}"
