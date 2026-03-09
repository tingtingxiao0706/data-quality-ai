"""平台基类与数据画像，避免与具体适配器循环导入。"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class CoreDataProfile:
    """单平台核心数据画像，用于喂给 AI 做质量检测。"""
    platform_id: str
    platform_name: str
    table_name: str
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    sample_rows: list[dict[str, Any]]
    basic_stats: dict[str, Any]
    raw_df: pd.DataFrame = field(repr=False)

    def to_ai_context(self, max_sample_rows: int = 20) -> str:
        """生成给 AI 的上下文文本。"""
        lines = [
            f"平台: {self.platform_name} ({self.platform_id})",
            f"表: {self.table_name}",
            f"行数: {self.row_count}, 列数: {self.column_count}",
            f"列及类型: {self.dtypes}",
            "",
            "数值/空值概况:",
            str(self.basic_stats),
            "",
            "样本数据 (前{}行):".format(max_sample_rows),
            self.raw_df.head(max_sample_rows).to_string(),
        ]
        return "\n".join(lines)


class BasePlatformAdapter(ABC):
    """数据平台适配器基类。"""

    @property
    @abstractmethod
    def platform_id(self) -> str:
        pass

    @property
    @abstractmethod
    def platform_name(self) -> str:
        pass

    @abstractmethod
    def load_core_data(self) -> CoreDataProfile:
        """加载该平台核心数据并返回画像。"""
        pass


def profile_from_dataframe(
    platform_id: str,
    platform_name: str,
    table_name: str,
    df: pd.DataFrame,
) -> CoreDataProfile:
    """从 DataFrame 构建 CoreDataProfile。"""
    basic = {}
    for col in df.columns:
        s = df[col]
        null_pct = s.isna().mean()
        basic[col] = {"null_pct": round(null_pct, 4)}
        if pd.api.types.is_numeric_dtype(s):
            basic[col].update({
                "min": s.min(),
                "max": s.max(),
                "mean": round(s.mean(), 4) if s.notna().any() else None,
            })
    sample = df.head(20).replace({pd.NA: None}).to_dict("records")
    return CoreDataProfile(
        platform_id=platform_id,
        platform_name=platform_name,
        table_name=table_name,
        row_count=len(df),
        column_count=len(df.columns),
        columns=list(df.columns),
        dtypes={k: str(v) for k, v in df.dtypes.items()},
        sample_rows=sample,
        basic_stats=basic,
        raw_df=df,
    )
