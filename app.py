from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from routers.api import router as api_router

app = FastAPI(title="香港疫情监控大屏", version="1.0.0")

app.include_router(api_router)

STATIC_PATH = Path(__file__).parent / "static"
TEMPLATE_PATH = Path(__file__).parent / "templates"

app.mount("/static", StaticFiles(directory=STATIC_PATH), name="static")

@app.get("/", response_class=HTMLResponse)
def index():
    """主页"""
    with open(TEMPLATE_PATH / "index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}
