"""标记相关API"""
from __future__ import annotations
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.models import Marker, Stock, MarkerType
from app.schemas import MarkerCreate, MarkerUpdate, MarkerResponse, MarkerWithStock
from app.services import export_service

router = APIRouter(prefix="/markers", tags=["markers"])


@router.get("", response_model=list[MarkerWithStock])
async def get_markers(
    stock_id: Optional[int] = None,
    type: Optional[MarkerType] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取标记列表"""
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
    return result.scalars().all()


@router.post("", response_model=MarkerResponse)
async def create_marker(marker: MarkerCreate, db: AsyncSession = Depends(get_db)):
    """创建标记"""
    # 验证股票存在
    result = await db.execute(select(Stock).where(Stock.id == marker.stock_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="股票不存在")

    db_marker = Marker(**marker.model_dump())
    db.add(db_marker)
    await db.commit()
    await db.refresh(db_marker)
    return db_marker


@router.get("/{marker_id}", response_model=MarkerWithStock)
async def get_marker(marker_id: int, db: AsyncSession = Depends(get_db)):
    """获取标记详情"""
    result = await db.execute(
        select(Marker).options(selectinload(Marker.stock)).where(Marker.id == marker_id)
    )
    marker = result.scalar_one_or_none()
    if not marker:
        raise HTTPException(status_code=404, detail="标记不存在")
    return marker


@router.put("/{marker_id}", response_model=MarkerResponse)
async def update_marker(marker_id: int, marker: MarkerUpdate, db: AsyncSession = Depends(get_db)):
    """更新标记"""
    print(f"DEBUG: 更新标记 {marker_id}, 接收数据: {marker}")
    print(f"DEBUG: marker 类型: {type(marker)}, 字段: {marker.model_fields_set}")

    result = await db.execute(select(Marker).where(Marker.id == marker_id))
    db_marker = result.scalar_one_or_none()
    if not db_marker:
        raise HTTPException(status_code=404, detail="标记不存在")

    update_data = marker.model_dump(exclude_unset=True)
    print(f"DEBUG: 更新数据: {update_data}")
    for field, value in update_data.items():
        setattr(db_marker, field, value)

    await db.commit()
    await db.refresh(db_marker)
    return db_marker


@router.delete("/{marker_id}")
async def delete_marker(marker_id: int, db: AsyncSession = Depends(get_db)):
    """删除标记"""
    result = await db.execute(select(Marker).where(Marker.id == marker_id))
    marker = result.scalar_one_or_none()
    if not marker:
        raise HTTPException(status_code=404, detail="标记不存在")

    await db.delete(marker)
    await db.commit()
    return {"message": "删除成功"}


@router.get("/stock/{stock_id}/export")
async def export_stock_markers(stock_id: int, db: AsyncSession = Depends(get_db)):
    """导出单只股票的标记为Markdown"""
    # 获取股票信息
    result = await db.execute(select(Stock).where(Stock.id == stock_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")

    # 获取标记
    result = await db.execute(
        select(Marker).where(Marker.stock_id == stock_id).order_by(Marker.date.desc())
    )
    markers = result.scalars().all()

    stock_info = {
        "name": stock.name,
        "code": stock.code,
        "market": stock.market.value
    }

    markdown = export_service.markers_to_markdown(
        markers,
        stock_info,
        f"{stock.name}({stock.code}) 交易记录"
    )

    return Response(
        content=markdown,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={stock.code}_records.md"}
    )
