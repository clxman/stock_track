"""定时任务 - 价格监控"""
from datetime import datetime
from decimal import Decimal
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import AsyncSessionLocal
from app.models import PriceAlert, AlertDirection
from app.services import stock_data_service, notification_service
from app.core.config import get_settings

scheduler = AsyncIOScheduler()


async def check_price_alerts():
    """检查价格提醒"""
    settings = get_settings()
    print(f"[{datetime.now()}] 开始检查价格提醒...")

    async with AsyncSessionLocal() as db:
        # 获取所有活跃的监控
        result = await db.execute(
            select(PriceAlert)
            .options(selectinload(PriceAlert.stock))
            .where(PriceAlert.is_active == True)
            .where(PriceAlert.is_triggered == False)
        )
        alerts = result.scalars().all()

        print(f"当前有 {len(alerts)} 个活跃监控")

        for alert in alerts:
            try:
                # 获取实时价格（使用异步版本避免事件循环冲突）
                current_price = await stock_data_service.get_realtime_price_async(
                    alert.stock.code,
                    alert.stock.market
                )

                if current_price is None:
                    print(f"⚠️  {alert.stock.name}({alert.stock.code}) 获取价格失败")
                    continue

                # 打印检查信息
                direction_str = "向上突破" if alert.direction == AlertDirection.ABOVE else "向下突破"
                print(f"检查 {alert.stock.name}({alert.stock.code}): "
                      f"当前价格={current_price}, 目标={alert.target_price}, "
                      f"方向={direction_str}")

                # 检查是否触发
                triggered = False
                if alert.direction == AlertDirection.ABOVE and current_price >= alert.target_price:
                    triggered = True
                elif alert.direction == AlertDirection.BELOW and current_price <= alert.target_price:
                    triggered = True

                if triggered:
                    print(f"✓ 触发提醒: {alert.stock.name} 当前价格 {current_price}, 目标 {alert.target_price}")

                    # 发送通知
                    await notification_service.send_price_alert(
                        stock_name=alert.stock.name,
                        stock_code=alert.stock.code,
                        current_price=str(current_price),
                        target_price=str(alert.target_price),
                        direction=alert.direction.value,
                        note=alert.note,
                        notify_email=alert.notify_email,
                        notify_wechat=alert.notify_wechat,
                        to_email=settings.smtp_user
                    )

                    # 更新状态
                    alert.is_triggered = True
                    alert.triggered_at = datetime.now()
                    await db.commit()

            except Exception as e:
                print(f"检查提醒失败 {alert.stock.code}: {e}")

    print(f"[{datetime.now()}] 价格提醒检查完成")


def start_scheduler():
    """启动定时任务"""
    settings = get_settings()
    interval = settings.check_interval_minutes

    # 根据配置的间隔时间检查价格
    scheduler.add_job(check_price_alerts, "interval", minutes=interval, id="price_check")
    scheduler.start()
    print(f"定时任务已启动 - 每 {interval} 分钟检查一次价格")


def stop_scheduler():
    """停止定时任务"""
    scheduler.shutdown()
    print("定时任务已停止")
