"""Mock 数据：库存/商品平台核心数据。"""
import pandas as pd
import random
from .base import BasePlatformAdapter, CoreDataProfile, profile_from_dataframe


def generate_mock_inventory() -> pd.DataFrame:
    """生成模拟库存核心数据（负库存、空 SKU、重复等）。"""
    random.seed(44)
    n = 80
    rows = []
    seen_sku = set()
    for i in range(n):
        if random.random() < 0.03:
            sku = None  # 空 SKU
        else:
            sku = f"SKU{1000 + i}" if i % 7 != 0 else f"SKU{1000 + i - 7}"  # 部分重复
        qty = random.randint(0, 500)
        if random.random() < 0.05:
            qty = -qty  # 负库存
        rows.append({
            "sku": sku,
            "warehouse_id": random.choice(["WH01", "WH02", "WH03"]),
            "quantity": qty,
            "updated_at": f"2025-03-0{random.randint(1, 8)} 12:00:00",
        })
    return pd.DataFrame(rows)


class InventoryAdapter(BasePlatformAdapter):
    """库存平台适配器（Mock）。"""

    @property
    def platform_id(self) -> str:
        return "inventory"

    @property
    def platform_name(self) -> str:
        return "库存/商品平台"

    def load_core_data(self) -> CoreDataProfile:
        df = generate_mock_inventory()
        return profile_from_dataframe(
            self.platform_id,
            self.platform_name,
            "inventory",
            df,
        )
