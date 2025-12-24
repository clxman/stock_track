from datetime import datetime
from datetime import date as DateType
from decimal import Decimal
from typing import Optional, Union
from pydantic import BaseModel, ConfigDict
from app.models import MarketType, MarkerType, TradeType, AlertDirection


# ===== Stock Schemas =====
class StockBase(BaseModel):
    code: str
    name: str
    market: MarketType


class StockCreate(StockBase):
    pass


class StockResponse(StockBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ===== Marker Schemas =====
class MarkerBase(BaseModel):
    type: MarkerType
    date: DateType
    price: Optional[Decimal] = None
    reason: Optional[str] = None
    trade_type: Optional[TradeType] = None
    stop_loss: Optional[Decimal] = None
    take_profit: Optional[Decimal] = None


class MarkerCreate(MarkerBase):
    stock_id: int


class MarkerUpdate(BaseModel):
    type: Union[MarkerType, None] = None
    date: Union[DateType, None] = None
    price: Union[Decimal, None] = None
    reason: Union[str, None] = None
    trade_type: Union[TradeType, None] = None
    stop_loss: Union[Decimal, None] = None
    take_profit: Union[Decimal, None] = None


class MarkerResponse(MarkerBase):
    id: int
    stock_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MarkerWithStock(MarkerResponse):
    stock: StockResponse


# ===== PriceAlert Schemas =====
class PriceAlertBase(BaseModel):
    target_price: Decimal
    direction: AlertDirection
    note: Optional[str] = None
    notify_email: bool = True
    notify_wechat: bool = False


class PriceAlertCreate(PriceAlertBase):
    stock_id: int


class PriceAlertUpdate(BaseModel):
    target_price: Optional[Decimal] = None
    direction: Optional[AlertDirection] = None
    note: Optional[str] = None
    is_active: Optional[bool] = None
    notify_email: Optional[bool] = None
    notify_wechat: Optional[bool] = None


class PriceAlertResponse(PriceAlertBase):
    id: int
    stock_id: int
    is_active: bool
    is_triggered: bool
    triggered_at: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PriceAlertWithStock(PriceAlertResponse):
    stock: StockResponse


# ===== Kline Schemas =====
class KlineData(BaseModel):
    date: DateType
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


class KlineWithMarkers(BaseModel):
    klines: list[KlineData]
    markers: list[MarkerResponse]


# ===== Timeline Schemas =====
class TimelineItem(BaseModel):
    marker: MarkerWithStock
    stock_name: str
    stock_code: str


class TimelineExport(BaseModel):
    items: list[TimelineItem]
    markdown: str
