"""价格监控相关API"""
from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.models import PriceAlert, Stock
from app.schemas import PriceAlertCreate, PriceAlertUpdate, PriceAlertResponse, PriceAlertWithStock

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[PriceAlertWithStock])
async def get_alerts(
    stock_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取价格监控列表"""
    query = select(PriceAlert).options(selectinload(PriceAlert.stock))

    if stock_id:
        query = query.where(PriceAlert.stock_id == stock_id)
    if is_active is not None:
        query = query.where(PriceAlert.is_active == is_active)

    query = query.order_by(PriceAlert.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.post("", response_model=PriceAlertResponse)
async def create_alert(alert: PriceAlertCreate, db: AsyncSession = Depends(get_db)):
    """创建价格监控"""
    # 验证股票存在
    result = await db.execute(select(Stock).where(Stock.id == alert.stock_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="股票不存在")

    db_alert = PriceAlert(**alert.model_dump())
    db.add(db_alert)
    await db.commit()
    await db.refresh(db_alert)
    return db_alert


@router.get("/{alert_id}", response_model=PriceAlertWithStock)
async def get_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """获取监控详情"""
    result = await db.execute(
        select(PriceAlert).options(selectinload(PriceAlert.stock)).where(PriceAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="监控不存在")
    return alert


@router.put("/{alert_id}", response_model=PriceAlertResponse)
async def update_alert(alert_id: int, alert: PriceAlertUpdate, db: AsyncSession = Depends(get_db)):
    """更新监控"""
    result = await db.execute(select(PriceAlert).where(PriceAlert.id == alert_id))
    db_alert = result.scalar_one_or_none()
    if not db_alert:
        raise HTTPException(status_code=404, detail="监控不存在")

    update_data = alert.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_alert, field, value)

    await db.commit()
    await db.refresh(db_alert)
    return db_alert


@router.delete("/{alert_id}")
async def delete_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """删除监控"""
    result = await db.execute(select(PriceAlert).where(PriceAlert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="监控不存在")

    await db.delete(alert)
    await db.commit()
    return {"message": "删除成功"}
