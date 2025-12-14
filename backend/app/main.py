"""FastAPI 主应用"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
