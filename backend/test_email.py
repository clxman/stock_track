"""测试邮件发送功能"""
import asyncio
from app.services.notification import notification_service

async def test_email():
    print("开始测试邮件发送...")

    # 测试1: 发送简单邮件
    try:
        success = await notification_service.send_email(
            to_email="clxman@163.com",
            subject="【股票监控系统】测试邮件",
            content="""
            <h2>邮件测试</h2>
            <p>这是一封来自股票监控系统的测试邮件。</p>
            <p>如果您收到这封邮件，说明邮件配置正确！</p>
            <br>
            <p>测试时间: 2025-12-14</p>
            """
        )
        print(f"✓ 简单邮件发送结果: {'成功' if success else '失败'}")
    except Exception as e:
        print(f"✗ 简单邮件发送失败: {e}")

    # 测试2: 发送价格提醒邮件
    try:
        await notification_service.send_price_alert(
            stock_name="药明康德",
            stock_code="603259",
            current_price="99.65",
            target_price="90.00",
            direction="above",
            note="这是测试价格提醒",
            notify_email=True,
            notify_wechat=False,
            to_email="clxman@163.com"
        )
        print("✓ 价格提醒邮件发送完成")
    except Exception as e:
        print(f"✗ 价格提醒邮件发送失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_email())
