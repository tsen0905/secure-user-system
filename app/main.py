from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.ratelimit import limiter, _rate_limit_exceeded_handler, RateLimitExceeded
from app.db.database import init_db
from app.api.v1.api import api_router

# 初始化日誌
setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 啟動時執行：資料庫連線
    await init_db()
    yield
    # 關閉時執行

app = FastAPI(
    title="安全會員管理系統",
    description="整合 JWT 驗證、角色權限控管 (RBAC) 與安全稽核的高安全性後端 API。",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    swagger_ui_parameters={"displayRequestDuration": True}
)

# 註冊速率限制
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# 全域異常處理：防止直接拋出 500 給前端
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"伺服器內部錯誤: {str(exc)}"}
    )

# CORS 設定
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# 註冊 API 路由
app.include_router(api_router, prefix=settings.API_V1_STR)

# 掛載靜態檔案 (用於簡易中文前端)
app.mount("/view", StaticFiles(directory="app/static", html=True), name="static")

@app.get("/")
async def root():
    return {
        "message": "歡迎使用安全會員管理系統",
        "docs": "/docs",
        "frontend": "/view"
    }
