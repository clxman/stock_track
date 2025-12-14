from __future__ import annotations
import enum
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, Numeric, Text, Date, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class MarketType(str, enum.Enum):
    A = "A"      # A股
    HK = "HK"    # 港股


class MarkerType(str, enum.Enum):
    BUY = "buy"         # 买入点
    SELL = "sell"       # 卖出点
    INSIGHT = "insight" # 感悟


class TradeType(str, enum.Enum):
    LONG = "long"   # 长期
    SWING = "swing" # 波动


class AlertDirection(str, enum.Enum):
    ABOVE = "above"  # 高于目标价
    BELOW = "below"  # 低于目标价


class Stock(Base):
    """股票表"""
    __tablename__ = "stocks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, comment="股票代码")
    name: Mapped[str] = mapped_column(String(100), comment="股票名称")
    market: Mapped[MarketType] = mapped_column(Enum(MarketType), comment="市场类型")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    markers: Mapped[list["Marker"]] = relationship(back_populates="stock", cascade="all, delete-orphan")
    alerts: Mapped[list["PriceAlert"]] = relationship(back_populates="stock", cascade="all, delete-orphan")


class Marker(Base):
    """标记表 - 买入点/卖出点/感悟"""
    __tablename__ = "markers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), index=True)
    type: Mapped[MarkerType] = mapped_column(Enum(MarkerType), comment="标记类型")
    date: Mapped[date] = mapped_column(Date, index=True, comment="K线日期")

    # 买入/卖出共用字段
    price: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True, comment="买入/卖出价格")
    reason: Mapped[str | None] = mapped_column(Text, nullable=True, comment="买入/卖出理由或感悟内容")
    trade_type: Mapped[TradeType | None] = mapped_column(Enum(TradeType), nullable=True, comment="交易类型")

    # 买入点专用字段
    stop_loss: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True, comment="止损点位")
    take_profit: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True, comment="止盈点位")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    stock: Mapped["Stock"] = relationship(back_populates="markers")


class PriceAlert(Base):
    """价格监控提醒"""
    __tablename__ = "price_alerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id"), index=True)
    target_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), comment="目标价格")
    direction: Mapped[AlertDirection] = mapped_column(Enum(AlertDirection), comment="触发方向")
    note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="备注")

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    is_triggered: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否已触发")
    triggered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="触发时间")

    notify_email: Mapped[bool] = mapped_column(Boolean, default=True, comment="邮件通知")
    notify_wechat: Mapped[bool] = mapped_column(Boolean, default=False, comment="微信通知")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    stock: Mapped["Stock"] = relationship(back_populates="alerts")


class KlineCache(Base):
    """K线缓存"""
    __tablename__ = "kline_cache"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(String(20), index=True, comment="股票代码")
    date: Mapped[date] = mapped_column(Date, index=True, comment="日期")
    open: Mapped[Decimal] = mapped_column(Numeric(12, 4), comment="开盘价")
    high: Mapped[Decimal] = mapped_column(Numeric(12, 4), comment="最高价")
    low: Mapped[Decimal] = mapped_column(Numeric(12, 4), comment="最低价")
    close: Mapped[Decimal] = mapped_column(Numeric(12, 4), comment="收盘价")
    volume: Mapped[Decimal] = mapped_column(Numeric(20, 2), comment="成交量")

    class Meta:
        unique_together = [("stock_code", "date")]
