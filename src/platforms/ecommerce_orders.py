"""Mock 数据：电商订单平台核心数据。"""
import pandas as pd

from .base import BasePlatformAdapter, CoreDataProfile, profile_from_dataframe


def generate_mock_orders() -> pd.DataFrame:
    """生成模拟订单核心数据（故意掺入一些质量问题便于 AI 检测）。"""
    import random
    random.seed(42)
    n = 150
    platforms = ["APP", "H5", "PC"]
    statuses = ["paid", "shipped", "completed", "cancelled", "pending"]
    # 故意：少量空值、异常金额、错误状态
    orders = []
    for i in range(n):
        p = random.choice(platforms)
        status = random.choice(statuses)
        amount = round(random.uniform(10, 2000), 2)
        if random.random() < 0.03:  # 异常负金额
            amount = -amount
        if random.random() < 0.05:  # 空金额
            amount = None
        user_id = random.randint(10000, 99999) if random.random() > 0.02 else None  # 少量空 user_id
        created_at = f"2025-03-0{random.randint(1, 9)} {random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00"
        orders.append({
            "order_id": f"ORD{i+1000:06d}",
            "user_id": user_id,
            "platform": p,
            "amount": amount,
            "status": status,
            "created_at": created_at,
        })
    return pd.DataFrame(orders)


class EcommerceOrdersAdapter(BasePlatformAdapter):
    """电商订单平台适配器（Mock）。"""

    @property
    def platform_id(self) -> str:
        return "ecommerce_orders"

    @property
    def platform_name(self) -> str:
        return "电商订单平台"

    def load_core_data(self) -> CoreDataProfile:
        df = generate_mock_orders()
        return profile_from_dataframe(
            self.platform_id,
            self.platform_name,
            "orders",
            df,
        )
