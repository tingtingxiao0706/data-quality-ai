"""多数据平台核心数据抽象与适配。"""
from .base import (
    BasePlatformAdapter,
    CoreDataProfile,
    profile_from_dataframe,
)
from .ecommerce_orders import EcommerceOrdersAdapter
from .user_events import UserEventsAdapter
from .inventory import InventoryAdapter


def get_all_adapters() -> list[BasePlatformAdapter]:
    """返回所有已注册的平台适配器。"""
    return [
        EcommerceOrdersAdapter(),
        UserEventsAdapter(),
        InventoryAdapter(),
    ]


# 兼容旧名
_profile_from_dataframe = profile_from_dataframe
