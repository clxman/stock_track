#!/usr/bin/env python3
"""独立进程获取股票分钟级K线数据，用于聚合当日数据"""
import sys
import akshare as ak
from decimal import Decimal
from datetime import datetime

def get_today_kline(code: str, market: str):
    """获取当日K线数据（从分钟数据聚合）"""
    try:
        if market == "A":
            # A股分钟数据
            # 获取1分钟K线数据
            df = ak.stock_zh_a_hist_min_em(
                symbol=code,
                period='1',
                adjust='qfq'
            )

            if df is not None and not df.empty:
                # 只取今天的数据
                today = datetime.now().strftime('%Y-%m-%d')
                df['日期'] = df['时间'].str[:10]
                today_data = df[df['日期'] == today]

                if not today_data.empty:
                    # 聚合当日数据
                    open_price = Decimal(str(today_data.iloc[0]['开盘']))
                    high_price = Decimal(str(today_data['最高'].max()))
                    low_price = Decimal(str(today_data['最低'].min()))
                    close_price = Decimal(str(today_data.iloc[-1]['收盘']))
                    volume = Decimal(str(today_data['成交量'].sum()))

                    # 输出格式：开盘|最高|最低|收盘|成交量
                    print(f"{open_price}|{high_price}|{low_price}|{close_price}|{volume}")
                    return

        elif market == "HK":
            # 港股：使用分钟K线数据聚合（类似A股方式，只获取单只股票）
            hk_code = code.zfill(5)  # 补齐到5位

            # 使用分钟K线接口（只获取指定股票，速度更快）
            df = ak.stock_hk_hist_min_em(
                symbol=hk_code,
                period='1',
                adjust='qfq'
            )

            if df is not None and not df.empty:
                # 只取今天的数据
                today = datetime.now().strftime('%Y-%m-%d')
                df['日期'] = df['时间'].str[:10]
                today_data = df[df['日期'] == today]

                if not today_data.empty:
                    # 聚合当日数据
                    open_val = Decimal(str(today_data.iloc[0]['开盘']))
                    high_val = Decimal(str(today_data['最高'].max()))
                    low_val = Decimal(str(today_data['最低'].min()))
                    close_val = Decimal(str(today_data.iloc[-1]['收盘']))
                    volume = Decimal(str(today_data['成交量'].sum()))

                    # 输出格式：开盘|最高|最低|收盘|成交量
                    print(f"{open_val}|{high_val}|{low_val}|{close_val}|{volume}")
                    return

        print("NULL")

    except Exception as e:
        print(f"ERROR:{e}", file=sys.stderr)
        print("NULL")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: get_today_kline.py <code> <market>")
        sys.exit(1)

    code = sys.argv[1]
    market = sys.argv[2]
    get_today_kline(code, market)
