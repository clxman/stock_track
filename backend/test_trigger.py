"""直接测试邮件触发"""
import asyncio
from app.services.notification import notification_service

async def test_email_trigger():
    print("测试邮件触发功能...")

    # 测试1: 高于目标价的邮件
    await notification_service.send_price_alert(
        stock_name="药明康德",
        stock_code="603259",
        current_price="95.50",
        target_price="90.00",
        direction="above",
        note="模拟触发：股价突破90元",
        notify_email=True,
        notify_wechat=False,
        to_email="clxman@163.com"
    )
    print("✓ 突破90元邮件已发送")

    # 测试2: 低于目标价的邮件
    await notification_service.send_price_alert(
        stock_name="药明康德",
        stock_code="603259",
        current_price="79.80",
        target_price="80.00",
        direction="below",
        note="模拟触发：股价跌破80元",
        notify_email=True,
        notify_wechat=False,
        to_email="clxman@163.com"
    )
    print("✓ 跌破80元邮件已发送")

    print("邮件触发测试完成！请检查邮箱 clxman@163.com")

if __name__ == "__main__":
    asyncio.run(test_email_trigger())
