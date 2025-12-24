#!/usr/bin/env python3
"""
独立进程获取股票实时价格
避免事件循环冲突
"""
import sys
import akshare as ak
from decimal import Decimal

def get_price(code: str, market: str):
    """获取实时价格"""
    try:
        if market == "A":
            df = ak.stock_zh_a_spot_em()
            row = df[df["代码"] == code]
            if not row.empty:
                price = Decimal(str(row.iloc[0]["最新价"]))
                print(price)  # 输出价格到 stdout
                return
        else:  # HK
            df = ak.stock_hk_spot_em()
            row = df[df["代码"] == code]
            if not row.empty:
                price = Decimal(str(row.iloc[0]["最新价"]))
                print(price)
                return

        print("NULL")  # 未找到
    except Exception as e:
        print(f"ERROR:{e}", file=sys.stderr)
        print("NULL")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: get_price.py <code> <market>")
        sys.exit(1)

    code = sys.argv[1]
    market = sys.argv[2]
    get_price(code, market)
