"""时间线相关API"""
from __future__ import annotations
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.models import Marker, MarkerType
from app.services import export_service

router = APIRouter(prefix="/timeline", tags=["timeline"])


@router.get("")
async def get_timeline(
    stock_id: Optional[int] = None,
    type: Optional[MarkerType] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取时间线"""
    query = select(Marker).options(selectinload(Marker.stock))

    if stock_id:
        query = query.where(Marker.stock_id == stock_id)
    if type:
        query = query.where(Marker.type == type)
    if start_date:
        query = query.where(Marker.date >= start_date)
    if end_date:
        query = query.where(Marker.date <= end_date)

    query = query.order_by(Marker.date.desc())
    result = await db.execute(query)
    markers = result.scalars().all()

    timeline = []
    for marker in markers:
        timeline.append({
            "id": marker.id,
            "date": marker.date.isoformat(),
            "type": marker.type.value,
            "stock_id": marker.stock_id,
            "stock_name": marker.stock.name,
            "stock_code": marker.stock.code,
            "price": str(marker.price) if marker.price else None,
            "reason": marker.reason,
            "trade_type": marker.trade_type.value if marker.trade_type else None,
            "stop_loss": str(marker.stop_loss) if marker.stop_loss else None,
            "take_profit": str(marker.take_profit) if marker.take_profit else None,
        })

    return timeline


@router.get("/export")
async def export_timeline(
    stock_id: Optional[int] = None,
    type: Optional[MarkerType] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """导出时间线为Markdown"""
    query = select(Marker).options(selectinload(Marker.stock))

    if stock_id:
        query = query.where(Marker.stock_id == stock_id)
    if type:
        query = query.where(Marker.type == type)
    if start_date:
        query = query.where(Marker.date >= start_date)
    if end_date:
        query = query.where(Marker.date <= end_date)

    query = query.order_by(Marker.date.desc())
    result = await db.execute(query)
    markers = result.scalars().all()

    timeline_items = []
    for marker in markers:
        timeline_items.append({
            "date": marker.date.isoformat(),
            "type": marker.type.value,
            "stock_name": marker.stock.name,
            "stock_code": marker.stock.code,
            "price": str(marker.price) if marker.price else None,
            "reason": marker.reason,
            "trade_type": marker.trade_type.value if marker.trade_type else None,
            "stop_loss": str(marker.stop_loss) if marker.stop_loss else None,
            "take_profit": str(marker.take_profit) if marker.take_profit else None,
        })

    markdown = export_service.timeline_to_markdown(timeline_items)

    return Response(
        content=markdown,
        media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=timeline.md"}
    )
