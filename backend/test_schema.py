#!/usr/bin/env python3
"""测试 MarkerUpdate schema"""
import sys
sys.path.insert(0, '/home/clxman/code/stock_track/backend')

from app.schemas.schemas import MarkerUpdate
import json

# 测试数据 - 和前端发送的一样
test_data = {
    "type": "insight",
    "date": "2025-10-10",
    "reason": "test reason"
}

print("测试数据:", json.dumps(test_data, indent=2, ensure_ascii=False))
print()

try:
    marker = MarkerUpdate(**test_data)
    print("✓ 验证成功!")
    print("解析结果:", marker)
    print("模型字典:", marker.model_dump())
except Exception as e:
    print("✗ 验证失败!")
    print("错误类型:", type(e).__name__)
    print("错误信息:", str(e))
    import traceback
    traceback.print_exc()
