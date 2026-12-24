"""招聘助手 FastAPI 入口"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import SessionLocal, init_db
from .routers import jobs, sources, tasks
from .scheduler import shutdown_scheduler, start_scheduler
from .seed import seed_data

FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    start_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(title="招聘助手", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(sources.router)
app.include_router(tasks.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# 若前端已构建，则由后端直接提供页面（单服务部署）
if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    if full_path.startswith("api/") or full_path == "api":
        raise HTTPException(status_code=404, detail="接口不存在")
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        target = FRONTEND_DIST / full_path
        if full_path and target.is_file() and target.resolve().is_relative_to(FRONTEND_DIST.resolve()):
            return FileResponse(str(target))
        return FileResponse(str(index_file))
    return {"message": "招聘助手 API 已启动，请访问 /docs 查看接口文档，或先构建前端"}
