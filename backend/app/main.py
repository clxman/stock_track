"""FastAPI 主应用"""
import sys
import os

# 在任何其他导入之前，阻止 nest_asyncio 的 patch 行为
os.environ['NEST_ASYNCIO_ENABLED'] = '0'

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from app.api import stocks_router, markers_router, alerts_router, timeline_router
from app.core.scheduler import start_scheduler, stop_scheduler
from app.core.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_scheduler()
    yield
    # 关闭时
    stop_scheduler()


app = FastAPI(
    title="股票K线跟踪系统",
    description="股票K线跟踪、标记管理、价格监控系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 添加验证错误处理器
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = await request.body()  # 只读取一次
    print(f"=== 验证错误 ===")
    print(f"URL: {request.url}")
    print(f"方法: {request.method}")
    print(f"错误详情: {exc.errors()}")
    print(f"请求体: {body.decode('utf-8') if body else 'N/A'}")
    print(f"===============")

    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )


# 注册路由
app.include_router(stocks_router, prefix="/api")
app.include_router(markers_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")
app.include_router(timeline_router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "股票K线跟踪系统 API"}


@app.get("/health")
async def health():
    return {"status": "ok"}
