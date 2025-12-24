#!/usr/bin/env python3
"""检查导入问题"""
import sys
sys.path.insert(0, '/home/clxman/code/stock_track/backend')

print("=== 检查导入 ===")
print()

# 步骤1: 导入 datetime.date
from datetime import date as date_type
print("1. datetime.date:", date_type)
print("   type:", type(date_type))
print()

# 步骤2: 导入 models
from app.models import MarkerType
print("2. 导入 models 后, date_type:", date_type)
print("   type:", type(date_type))
print()

# 步骤3: 尝试导入 schemas 看看会发生什么
print("3. 尝试导入 schemas...")
try:
    from app.schemas import schemas
    print("   schemas 模块:", schemas)
    print("   schemas.__dict__ 中的 'date':", schemas.__dict__.get('date', 'NOT FOUND'))
except Exception as e:
    print("   导入失败:", e)
    import traceback
    traceback.print_exc()
