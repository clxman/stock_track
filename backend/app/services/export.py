"""导出服务 - Markdown导出"""
from datetime import date
from app.models import MarkerType, TradeType


class ExportService:
    """导出服务"""

    @staticmethod
    def markers_to_markdown(markers: list, stock_info: dict | None = None, title: str = "交易记录") -> str:
        """将标记导出为Markdown"""
        lines = [f"# {title}\n"]

        if stock_info:
            lines.append(f"**股票:** {stock_info['name']} ({stock_info['code']})\n")
            lines.append(f"**市场:** {'A股' if stock_info['market'] == 'A' else '港股'}\n")
            lines.append(f"**导出时间:** {date.today()}\n")
            lines.append("---\n")

        # 按类型分组
        buys = [m for m in markers if m.type == MarkerType.BUY]
        sells = [m for m in markers if m.type == MarkerType.SELL]
        insights = [m for m in markers if m.type == MarkerType.INSIGHT]

        if buys:
            lines.append("## 买入记录\n")
            for m in sorted(buys, key=lambda x: x.date, reverse=True):
                lines.append(f"### {m.date}\n")
                lines.append(f"- **价格:** {m.price}\n")
                lines.append(f"- **类型:** {'长期' if m.trade_type == TradeType.LONG else '波动'}\n")
                if m.stop_loss:
                    lines.append(f"- **止损:** {m.stop_loss}\n")
                if m.take_profit:
                    lines.append(f"- **止盈:** {m.take_profit}\n")
                if m.reason:
                    lines.append(f"- **理由:** {m.reason}\n")
                lines.append("\n")

        if sells:
            lines.append("## 卖出记录\n")
            for m in sorted(sells, key=lambda x: x.date, reverse=True):
                lines.append(f"### {m.date}\n")
                lines.append(f"- **价格:** {m.price}\n")
                lines.append(f"- **类型:** {'长期' if m.trade_type == TradeType.LONG else '波动'}\n")
                if m.reason:
                    lines.append(f"- **理由:** {m.reason}\n")
                lines.append("\n")

        if insights:
            lines.append("## 感悟记录\n")
            for m in sorted(insights, key=lambda x: x.date, reverse=True):
                lines.append(f"### {m.date}\n")
                if m.reason:
                    lines.append(f"{m.reason}\n")
                lines.append("\n")

        return "".join(lines)

    @staticmethod
    def timeline_to_markdown(timeline_items: list, title: str = "交易时间线") -> str:
        """将时间线导出为Markdown"""
        lines = [f"# {title}\n"]
        lines.append(f"**导出时间:** {date.today()}\n")
        lines.append("---\n")

        # 按日期排序
        sorted_items = sorted(timeline_items, key=lambda x: x["date"], reverse=True)

        current_date = None
        for item in sorted_items:
            if item["date"] != current_date:
                current_date = item["date"]
                lines.append(f"\n## {current_date}\n")

            type_emoji = {"buy": "🟢", "sell": "🔴", "insight": "💡"}
            type_name = {"buy": "买入", "sell": "卖出", "insight": "感悟"}

            emoji = type_emoji.get(item["type"], "📌")
            type_text = type_name.get(item["type"], "标记")

            lines.append(f"\n### {emoji} {type_text} - {item['stock_name']} ({item['stock_code']})\n")

            if item.get("price"):
                lines.append(f"- **价格:** {item['price']}\n")
            if item.get("trade_type"):
                lines.append(f"- **类型:** {'长期' if item['trade_type'] == 'long' else '波动'}\n")
            if item.get("stop_loss"):
                lines.append(f"- **止损:** {item['stop_loss']}\n")
            if item.get("take_profit"):
                lines.append(f"- **止盈:** {item['take_profit']}\n")
            if item.get("reason"):
                lines.append(f"- **内容:** {item['reason']}\n")

        return "".join(lines)


export_service = ExportService()
