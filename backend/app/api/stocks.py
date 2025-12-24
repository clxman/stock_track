"""股票相关API"""
from __future__ import annotations
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models import Stock, MarketType
from app.schemas import StockCreate, StockResponse, KlineData
from app.services import stock_data_service

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/search")
async def search_stocks(
    keyword: str = Query(..., min_length=1),
    market: Optional[MarketType] = None
):
    """搜索股票"""
    results = stock_data_service.search_stock(keyword, market)
    return results


@router.get("", response_model=list[StockResponse])
async def get_stocks(db: AsyncSession = Depends(get_db)):
    """获取已添加的股票列表"""
    result = await db.execute(select(Stock).order_by(Stock.created_at.desc()))
    return result.scalars().all()


@router.post("", response_model=StockResponse)
async def add_stock(stock: StockCreate, db: AsyncSession = Depends(get_db)):
    """添加股票到跟踪列表"""
    # 检查是否已存在
    result = await db.execute(select(Stock).where(Stock.code == stock.code))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="股票已存在")

    db_stock = Stock(**stock.model_dump())
    db.add(db_stock)
    await db.commit()
    await db.refresh(db_stock)
    return db_stock


@router.get("/{stock_id}", response_model=StockResponse)
async def get_stock(stock_id: int, db: AsyncSession = Depends(get_db)):
    """获取股票详情"""
    result = await db.execute(select(Stock).where(Stock.id == stock_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")
    return stock


@router.delete("/{stock_id}")
async def delete_stock(stock_id: int, db: AsyncSession = Depends(get_db)):
    """删除股票"""
    result = await db.execute(select(Stock).where(Stock.id == stock_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")

    await db.delete(stock)
    await db.commit()
    return {"message": "删除成功"}


@router.get("/{stock_id}/kline", response_model=list[KlineData])
async def get_stock_kline(
    stock_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取股票K线数据（包含当天实时数据）"""
    result = await db.execute(select(Stock).where(Stock.id == stock_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")

    # 获取历史K线数据
    klines = stock_data_service.get_kline_data(stock.code, stock.market, start_date, end_date)

    # 如果查询包含今天，尝试添加当天的实时数据
    from datetime import date as date_type
    today = date_type.today()

    # 检查是否需要添加今天的数据
    include_today = (end_date is None or end_date >= today) and (start_date is None or start_date <= today)

    if include_today and klines:
        # 检查最后一条数据是否是今天
        last_date = klines[-1].date if klines else None

        if last_date != today:
            # 获取当日K线数据（从分钟数据聚合）
            today_data = await stock_data_service.get_today_kline_async(stock.code, stock.market)

            if today_data:
                # 解包数据：(开盘, 最高, 最低, 收盘, 成交量)
                open_price, high_price, low_price, close_price, volume = today_data

                from app.schemas import KlineData

                today_kline = KlineData(
                    date=today,
                    open=open_price,      # 真实开盘价
                    high=high_price,      # 真实最高价
                    low=low_price,        # 真实最低价
                    close=close_price,    # 最新收盘价（当前价）
                    volume=volume         # 真实成交量
                )

                klines.append(today_kline)
                print(f"已添加今日实时K线: {today}, 开={open_price}, 高={high_price}, 低={low_price}, 收={close_price}, 量={volume}")
            else:
                print(f"⚠️  无法获取今日K线数据，可能市场未开盘或数据源问题")

    return klines


@router.get("/{stock_id}/realtime")
async def get_realtime_price(stock_id: int, db: AsyncSession = Depends(get_db)):
    """获取实时价格"""
    result = await db.execute(select(Stock).where(Stock.id == stock_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")

    price = stock_data_service.get_realtime_price(stock.code, stock.market)
    return {"price": str(price) if price else None}
