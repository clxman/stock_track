"""通知服务 - 邮件和微信通知"""
from __future__ import annotations
from typing import Optional
import aiosmtplib
import httpx
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import get_settings


class NotificationService:
    """通知服务"""

    def __init__(self):
        self.settings = get_settings()

    async def send_email(self, to_email: str, subject: str, content: str) -> bool:
        """发送邮件"""
        if not self.settings.smtp_user or not self.settings.smtp_password:
            print("邮件配置未设置")
            return False

        try:
            message = MIMEMultipart()
            message["From"] = self.settings.smtp_from
            message["To"] = to_email
            message["Subject"] = subject
            message.attach(MIMEText(content, "html", "utf-8"))

            await aiosmtplib.send(
                message,
                hostname=self.settings.smtp_host,
                port=self.settings.smtp_port,
                username=self.settings.smtp_user,
                password=self.settings.smtp_password,
                use_tls=True,
            )
            return True
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False

    async def send_wechat(self, title: str, content: str) -> bool:
        """通过Server酱发送微信通知"""
        if not self.settings.serverchan_key:
            print("Server酱配置未设置")
            return False

        try:
            url = f"https://sctapi.ftqq.com/{self.settings.serverchan_key}.send"
            async with httpx.AsyncClient() as client:
                response = await client.post(url, data={
                    "title": title,
                    "desp": content
                })
                result = response.json()
                return result.get("code") == 0
        except Exception as e:
            print(f"发送微信通知失败: {e}")
            return False

    async def send_price_alert(
        self,
        stock_name: str,
        stock_code: str,
        current_price: str,
        target_price: str,
        direction: str,
        note: Optional[str],
        notify_email: bool,
        notify_wechat: bool,
        to_email: Optional[str] = None
    ):
        """发送价格提醒"""
        direction_text = "突破" if direction == "above" else "跌破"
        title = f"【股票提醒】{stock_name}({stock_code}) {direction_text} {target_price}"

        content = f"""
        <h2>股票价格提醒</h2>
        <p><strong>股票:</strong> {stock_name} ({stock_code})</p>
        <p><strong>当前价格:</strong> {current_price}</p>
        <p><strong>目标价格:</strong> {target_price}</p>
        <p><strong>触发条件:</strong> {direction_text}目标价</p>
        """
        if note:
            content += f"<p><strong>备注:</strong> {note}</p>"

        if notify_email and to_email:
            await self.send_email(to_email, title, content)

        if notify_wechat:
            markdown_content = f"""
### 股票价格提醒

- **股票:** {stock_name} ({stock_code})
- **当前价格:** {current_price}
- **目标价格:** {target_price}
- **触发条件:** {direction_text}目标价
"""
            if note:
                markdown_content += f"- **备注:** {note}"
            await self.send_wechat(title, markdown_content)


notification_service = NotificationService()
