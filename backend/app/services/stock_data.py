"""股票数据服务 - 使用AKShare获取A股和港股数据"""
from __future__ import annotations
from typing import Optional
import asyncio
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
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

        # 搜索港股 - 使用一些知名港股作为搜索结果
        if market is None or market == MarketType.HK:
            try:
                # 由于网络问题，使用预定义的港股列表进行搜索
                hk_stocks = [
                    {"code": "00700", "name": "腾讯控股"},
                    {"code": "09988", "name": "阿里巴巴"},
                    {"code": "03690", "name": "美团"},
                    {"code": "01024", "name": "快手"},
                    {"code": "01810", "name": "小米集团"},
                    {"code": "02318", "name": "中国平安"},
                    {"code": "00388", "name": "香港交易所"},
                    {"code": "01398", "name": "工商银行"},
                    {"code": "00388", "name": "港交所"},
                    {"code": "00005", "name": "汇丰控股"},
                ]

                for stock in hk_stocks:
                    if keyword.lower() in stock["name"] or keyword.lower() in stock["code"]:
                        results.append({
                            "code": stock["code"],
                            "name": stock["name"],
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
            # 默认获取5年数据（约1250个交易日）
            # 如果需要更多历史数据，可以通过API参数指定start_date
            start_date = end_date - timedelta(days=365 * 5)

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

        # 如果腾讯失败，尝试备用数据源
        max_retries = 2
        for attempt in range(max_retries):
            try:
                if market == MarketType.A:
                    # 尝试东方财富A股数据
                    df = ak.stock_zh_a_hist(
                        symbol=code,
                        period="daily",
                        start_date=start_str,
                        end_date=end_str,
                        adjust="qfq"
                    )
                    if df is not None and not df.empty:
                        return StockDataService._parse_a_stock_kline(df)
                elif market == MarketType.HK:
                    # 港股使用 stock_hk_daily 接口
                    hk_code = StockDataService._normalize_hk_code(code)
                    print(f"使用港股数据源获取: {hk_code}")

                    df = ak.stock_hk_daily(
                        symbol=hk_code,
                        adjust="qfq"
                    )
                    if df is not None and not df.empty:
                        # 过滤日期范围
                        df['date'] = pd.to_datetime(df['date']).dt.date
                        df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
                        df = df.sort_values('date')
                        print(f"港股数据源成功获取 {len(df)} 条数据")
                        return StockDataService._parse_hk_daily_kline(df)

            except Exception as e:
                print(f"数据源失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2)
                else:
                    print(f"所有数据源都失败了: {code}")

        return []

    @staticmethod
    def _normalize_hk_code(code: str) -> str:
        """标准化港股代码格式
        确保为5位数字格式，如 00700
        """
        # 移除可能的非数字字符
        clean_code = ''.join(filter(str.isdigit, str(code)))

        # 补齐到5位
        if len(clean_code) < 5:
            clean_code = clean_code.zfill(5)
        elif len(clean_code) > 5:
            clean_code = clean_code[-5:]  # 取最后5位

        return clean_code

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
    def _parse_hk_daily_kline(df: pd.DataFrame) -> list[KlineData]:
        """解析港股 daily 接口K线数据"""
        klines = []
        for _, row in df.iterrows():
            try:
                klines.append(KlineData(
                    date=row["date"],
                    open=Decimal(str(row["open"])),
                    high=Decimal(str(row["high"])),
                    low=Decimal(str(row["low"])),
                    close=Decimal(str(row["close"])),
                    volume=Decimal(str(row["volume"]))
                ))
            except Exception as e:
                print(f"解析港股 daily K线数据失败: {e}")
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
    def _get_realtime_price_sync(code: str, market: MarketType) -> Optional[Decimal]:
        """获取实时价格（同步版本，通过独立进程避免事件循环冲突）"""
        try:
            # 获取脚本路径
            script_path = Path(__file__).parent.parent / "scripts" / "get_price.py"

            # 使用 subprocess 在独立进程中执行
            result = subprocess.run(
                [sys.executable, str(script_path), code, market.value],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                output = result.stdout.strip()
                if output and output != "NULL":
                    return Decimal(output)
            else:
                print(f"获取实时价格失败: {result.stderr}")

        except subprocess.TimeoutExpired:
            print(f"获取实时价格超时: {code}")
        except Exception as e:
            print(f"获取实时价格失败: {e}")
        return None

    @staticmethod
    def get_realtime_price(code: str, market: MarketType) -> Optional[Decimal]:
        """获取实时价格（同步接口，保持兼容）"""
        return StockDataService._get_realtime_price_sync(code, market)

    @staticmethod
    async def get_realtime_price_async(code: str, market: MarketType) -> Optional[Decimal]:
        """获取实时价格（异步版本）"""
        # 使用 asyncio.to_thread 在独立线程中运行，完全隔离事件循环
        return await asyncio.to_thread(
            StockDataService._get_realtime_price_sync,
            code,
            market
        )

    @staticmethod
    def _get_today_kline_sync(code: str, market: MarketType) -> Optional[tuple]:
        """获取当日K线数据（同步版本，通过独立进程避免事件循环冲突）

        返回: (开盘价, 最高价, 最低价, 收盘价, 成交量) 或 None
        """
        try:
            # 获取脚本路径
            script_path = Path(__file__).parent.parent / "scripts" / "get_today_kline.py"

            # 根据市场类型设置不同的超时时间
            # A股使用分钟数据，需要更长时间；港股使用实时行情，更快
            timeout = 20 if market == MarketType.A else 10

            # 使用 subprocess 在独立进程中执行
            result = subprocess.run(
                [sys.executable, str(script_path), code, market.value],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            if result.returncode == 0:
                output = result.stdout.strip()
                if output and output != "NULL":
                    # 解析格式: 开盘|最高|最低|收盘|成交量
                    parts = output.split('|')
                    if len(parts) == 5:
                        return (
                            Decimal(parts[0]),  # 开盘
                            Decimal(parts[1]),  # 最高
                            Decimal(parts[2]),  # 最低
                            Decimal(parts[3]),  # 收盘
                            Decimal(parts[4])   # 成交量
                        )
            else:
                print(f"获取当日K线失败: {result.stderr}")

        except subprocess.TimeoutExpired:
            print(f"获取{market.value}股当日K线超时: {code}")
        except Exception as e:
            print(f"获取当日K线失败: {e}")
        return None

    @staticmethod
    async def get_today_kline_async(code: str, market: MarketType) -> Optional[tuple]:
        """获取当日K线数据（异步版本）

        返回: (开盘价, 最高价, 最低价, 收盘价, 成交量) 或 None
        """
        return await asyncio.to_thread(
            StockDataService._get_today_kline_sync,
            code,
            market
        )


stock_data_service = StockDataService()
