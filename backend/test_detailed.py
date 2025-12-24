#!/usr/bin/env python3
"""详细测试 MarkerUpdate"""
import sys
sys.path.insert(0, '/home/clxman/code/stock_track/backend')

from app.schemas.schemas import MarkerUpdate
from datetime import date
import json

print("=== MarkerUpdate 字段信息 ===")
print()
print("model_fields:")
for field_name, field_info in MarkerUpdate.model_fields.items():
    print(f"  {field_name}:")
    print(f"    annotation: {field_info.annotation}")
    print(f"    default: {field_info.default}")
    print(f"    is_required: {field_info.is_required()}")
print()

# 测试1: 不传 date
print("测试1: 不传 date 字段")
try:
    m1 = MarkerUpdate(type="insight", reason="test")
    print("  ✓ 成功:", m1.model_dump())
except Exception as e:
    print("  ✗ 失败:", e)
print()

# 测试2: 传 None
print("测试2: date=None")
try:
    m2 = MarkerUpdate(type="insight", date=None, reason="test")
    print("  ✓ 成功:", m2.model_dump())
except Exception as e:
    print("  ✗ 失败:", e)
print()

# 测试3: 传 date 对象
print("测试3: date=date(2025, 10, 10)")
try:
    m3 = MarkerUpdate(type="insight", date=date(2025, 10, 10), reason="test")
    print("  ✓ 成功:", m3.model_dump())
except Exception as e:
    print("  ✗ 失败:", e)
print()

# 测试4: 传字符串 (这是前端发送的)
print("测试4: date='2025-10-10' (字符串)")
try:
    m4 = MarkerUpdate(type="insight", date="2025-10-10", reason="test")
    print("  ✓ 成功:", m4.model_dump())
except Exception as e:
    print("  ✗ 失败:", e)
    print("  错误类型:", type(e).__name__)
