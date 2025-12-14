"""股票数据服务 - 使用AKShare获取A股和港股数据"""
from __future__ import annotations
from typing import Optional
import akshare as ak
import pandas as pd
from datetime import date, datetime, timedelta
from decimal import Decimal
from app.schemas import KlineData
from app.models import MarketType


class StockDataService:
    """股票数据服务"""

    @staticmethod
    def search_stock(keyword: str, market: Optional[MarketType] = None) -> list[dict]:
        """搜索股票"""
        results = []

        # 搜索A股
        if market is None or market == MarketType.A:
            try:
                df = ak.stock_info_a_code_name()
                df_filtered = df[
                    df["code"].str.contains(keyword, case=False) |
                    df["name"].str.contains(keyword, case=False)
                ]
                for _, row in df_filtered.head(20).iterrows():
                    results.append({
                        "code": row["code"],
                        "name": row["name"],
                        "market": "A"
                    })
            except Exception as e:
                print(f"搜索A股失败: {e}")

        # 搜索港股
        if market is None or market == MarketType.HK:
            try:
                df = ak.stock_hk_spot_em()
                df_filtered = df[
                    df["代码"].str.contains(keyword, case=False) |
                    df["名称"].str.contains(keyword, case=False)
                ]
                for _, row in df_filtered.head(20).iterrows():
                    results.append({
                        "code": row["代码"],
                        "name": row["名称"],
                        "market": "HK"
                    })
            except Exception as e:
                print(f"搜索港股失败: {e}")

        return results[:30]

    @staticmethod
    def get_kline_data(code: str, market: MarketType, start_date: Optional[date] = None, end_date: Optional[date] = None) -> list[KlineData]:
        """获取K线数据"""
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=365)

        start_str = start_date.strftime("%Y%m%d")
        end_str = end_date.strftime("%Y%m%d")

        # 优先使用腾讯数据源（更稳定）
        if market == MarketType.A:
            try:
                # 腾讯接口需要添加市场前缀
                # 上海: sh, 深圳: sz
                tx_code = StockDataService._convert_to_tx_code(code)
                print(f"使用腾讯数据源获取: {tx_code}")

                df = ak.stock_zh_a_hist_tx(
                    symbol=tx_code,
                    start_date=start_str,
                    end_date=end_str,
                    adjust="qfq"
                )
                if df is not None and not df.empty:
                    print(f"腾讯数据源成功获取 {len(df)} 条数据")
                    return StockDataService._parse_tx_kline(df)
            except Exception as e:
                print(f"腾讯数据源失败: {e}")

        # 如果腾讯失败，尝试东方财富（重试2次）
        max_retries = 2
        for attempt in range(max_retries):
            try:
                if market == MarketType.A:
                    df = ak.stock_zh_a_hist(
                        symbol=code,
                        period="daily",
                        start_date=start_str,
                        end_date=end_str,
                        adjust="qfq"
                    )
                    if df is not None and not df.empty:
                        return StockDataService._parse_a_stock_kline(df)
                else:
                    df = ak.stock_hk_hist(
                        symbol=code,
                        period="daily",
                        start_date=start_str,
                        end_date=end_str,
                        adjust="qfq"
                    )
                    if df is not None and not df.empty:
                        return StockDataService._parse_hk_stock_kline(df)
            except Exception as e:
                print(f"东方财富数据源失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2)
                else:
                    print(f"所有数据源都失败了: {code}")

        return []

    @staticmethod
    def _convert_to_tx_code(code: str) -> str:
        """将股票代码转换为腾讯格式
        上海: 60/68开头 -> sh
        深圳: 00/30开头 -> sz
        """
        if code.startswith(('60', '68')):
            return f'sh{code}'
        elif code.startswith(('00', '30')):
            return f'sz{code}'
        else:
            # 默认深圳
            return f'sz{code}'

    @staticmethod
    def _parse_tx_kline(df: pd.DataFrame) -> list[KlineData]:
        """解析腾讯数据源K线数据"""
        klines = []
        for _, row in df.iterrows():
            try:
                klines.append(KlineData(
                    date=pd.to_datetime(row["date"]).date(),
                    open=Decimal(str(row["open"])),
                    high=Decimal(str(row["high"])),
                    low=Decimal(str(row["low"])),
                    close=Decimal(str(row["close"])),
                    volume=Decimal(str(row["amount"]))
                ))
            except Exception as e:
                print(f"解析腾讯K线数据失败: {e}")
                continue
        return klines

    @staticmethod
    def _parse_a_stock_kline(df: pd.DataFrame) -> list[KlineData]:
        """解析A股K线数据"""
        klines = []
        for _, row in df.iterrows():
            try:
                klines.append(KlineData(
                    date=pd.to_datetime(row["日期"]).date(),
                    open=Decimal(str(row["开盘"])),
                    high=Decimal(str(row["最高"])),
                    low=Decimal(str(row["最低"])),
                    close=Decimal(str(row["收盘"])),
                    volume=Decimal(str(row["成交量"]))
                ))
            except Exception as e:
                print(f"解析K线数据失败: {e}")
                continue
        return klines

    @staticmethod
    def _parse_hk_stock_kline(df: pd.DataFrame) -> list[KlineData]:
        """解析港股K线数据"""
        klines = []
        for _, row in df.iterrows():
            try:
                klines.append(KlineData(
                    date=pd.to_datetime(row["日期"]).date(),
                    open=Decimal(str(row["开盘"])),
                    high=Decimal(str(row["最高"])),
                    low=Decimal(str(row["最低"])),
                    close=Decimal(str(row["收盘"])),
                    volume=Decimal(str(row["成交量"]))
                ))
            except Exception as e:
                print(f"解析K线数据失败: {e}")
                continue
        return klines

    @staticmethod
    def get_realtime_price(code: str, market: MarketType) -> Optional[Decimal]:
        """获取实时价格"""
        try:
            if market == MarketType.A:
                df = ak.stock_zh_a_spot_em()
                row = df[df["代码"] == code]
                if not row.empty:
                    return Decimal(str(row.iloc[0]["最新价"]))
            else:
                df = ak.stock_hk_spot_em()
                row = df[df["代码"] == code]
                if not row.empty:
                    return Decimal(str(row.iloc[0]["最新价"]))
        except Exception as e:
            print(f"获取实时价格失败: {e}")
        return None


stock_data_service = StockDataService()
