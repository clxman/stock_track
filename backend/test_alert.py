"""测试价格监控功能"""
import asyncio
from decimal import Decimal
from app.core.database import AsyncSessionLocal
from app.services.notification import notification_service
from app.services import stock_data_service
from app.models import PriceAlert, Stock

async def test_alerts():
    print("开始测试价格监控功能...")

    async with AsyncSessionLocal() as db:
        # 获取所有活跃的监控
        from sqlalchemy import text
        result = await db.execute(
            text("SELECT pa.*, s.code, s.name, s.market FROM price_alerts pa "
                 "JOIN stocks s ON pa.stock_id = s.id "
                 "WHERE pa.is_active = true AND pa.is_triggered = false")
        )
        alerts = result.fetchall()

        print(f"找到 {len(alerts)} 个活跃的价格监控:")
        for alert in alerts:
            print(f"  - {alert.name}({alert.code}): 目标{alert.direction} {alert.target_price}")

        # 模拟价格检查（使用模拟价格，因为非交易日）
        for alert in alerts:
            try:
                # 非交易日使用模拟价格
                if alert.code == "603259":  # 药明康德
                    # 根据监控目标设置不同的模拟价格
                    if alert.direction == "above" and alert.target_price == "90.0000":
                        simulated_price = Decimal("91.50")  # 触发高于90
                    elif alert.direction == "below" and alert.target_price == "85.0000":
                        simulated_price = Decimal("84.00")  # 触发低于85
                    else:
                        simulated_price = Decimal("95.50")

                    print(f"\n检查 {alert.name}({alert.code}):")
                    print(f"  当前模拟价格: {simulated_price}")
                    print(f"  目标价格: {alert.target_price} ({alert.direction})")

                    # 检查是否触发
                    triggered = False
                    if alert.direction == "above" and simulated_price >= Decimal(alert.target_price):
                        triggered = True
                    elif alert.direction == "below" and simulated_price <= Decimal(alert.target_price):
                        triggered = True

                    if triggered:
                        print(f"  ✓ 触发条件满足!")

                        # 发送通知
                        await notification_service.send_price_alert(
                            stock_name=alert.name,
                            stock_code=alert.code,
                            current_price=str(simulated_price),
                            target_price=alert.target_price,
                            direction=alert.direction,
                            note=alert.note,
                            notify_email=alert.notify_email,
                            notify_wechat=alert.notify_wechat,
                            to_email="clxman@163.com"
                        )

                        print(f"  ✓ 邮件通知已发送")

                        # 更新数据库状态
                        from sqlalchemy import text
                        await db.execute(
                            text("UPDATE price_alerts SET is_triggered = true, triggered_at = NOW() WHERE id = :id"),
                            {"id": alert.id}
                        )
                        await db.commit()
                        print(f"  ✓ 监控状态已更新")

                    else:
                        print(f"  - 未触发条件")

            except Exception as e:
                print(f"  ✗ 检查失败: {e}")

    print("\n价格监控测试完成!")

if __name__ == "__main__":
    asyncio.run(test_alerts())