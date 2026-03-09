"""Mock 数据：用户行为埋点平台核心数据。"""
import pandas as pd
import random
from .base import BasePlatformAdapter, CoreDataProfile, profile_from_dataframe


def generate_mock_events() -> pd.DataFrame:
    """生成模拟埋点事件（含缺失、异常时间、非法 event_type）。"""
    random.seed(43)
    n = 200
    event_types = ["page_view", "click", "submit", "purchase", "unknown_event"]  # 含异常
    events = []
    for i in range(n):
        uid = random.randint(1000, 5000) if random.random() > 0.04 else None
        ts = f"2025-03-08T{random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00Z"
        if random.random() < 0.02:  # 错误时间格式
            ts = "invalid-date"
        events.append({
            "event_id": i + 1,
            "user_id": uid,
            "event_type": random.choice(event_types),
            "timestamp": ts,
            "page": random.choice(["/home", "/product", "/cart", None]),  # 部分空
        })
    return pd.DataFrame(events)


class UserEventsAdapter(BasePlatformAdapter):
    """用户行为埋点平台适配器（Mock）。"""

    @property
    def platform_id(self) -> str:
        return "user_events"

    @property
    def platform_name(self) -> str:
        return "用户行为埋点平台"

    def load_core_data(self) -> CoreDataProfile:
        df = generate_mock_events()
        return profile_from_dataframe(
            self.platform_id,
            self.platform_name,
            "events",
            df,
        )
