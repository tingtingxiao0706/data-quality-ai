"""借助 AI 完成核心数据质量检测。"""
import json
import os
from dataclasses import dataclass, field
from typing import Any

from openai import OpenAI

from .platforms import CoreDataProfile


@dataclass
class QualityIssue:
    """单条质量问题。"""
    severity: str  # high / medium / low
    dimension: str  # 完整性/一致性/准确性/时效性等
    description: str
    suggestion: str
    sample_evidence: str = ""


@dataclass
class AIQualityResult:
    """AI 质量检测结果。"""
    platform_id: str
    platform_name: str
    table_name: str
    overall_score: float  # 0-100
    summary: str
    issues: list[QualityIssue] = field(default_factory=list)
    raw_ai_response: dict[str, Any] = field(default_factory=dict, repr=False)


def _get_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not api_key:
        raise ValueError("请设置环境变量 OPENAI_API_KEY 或 OPENAI_KEY")
    return OpenAI(api_key=api_key, base_url=base_url if base_url else None)


def _parse_issues(obj: Any) -> list[QualityIssue]:
    issues = []
    for item in (obj if isinstance(obj, list) else []):
        if isinstance(item, dict):
            issues.append(QualityIssue(
                severity=str(item.get("severity", "medium")),
                dimension=str(item.get("dimension", "")),
                description=str(item.get("description", "")),
                suggestion=str(item.get("suggestion", "")),
                sample_evidence=str(item.get("sample_evidence", "")),
            ))
    return issues


def run_ai_quality_check(profile: CoreDataProfile) -> AIQualityResult:
    """
    基于 AI 对单平台核心数据做质量检测。
    将数据画像发给 LLM，要求返回结构化质量评估与问题列表。
    """
    client = _get_client()
    context = profile.to_ai_context(max_sample_rows=15)

    system_prompt = """你是一个数据质量专家。根据用户提供的「核心数据画像」（包含表结构、行数、列类型、空值概况、样本数据），
请从以下维度评估数据质量并给出可操作建议：
- 完整性：空值、缺失字段、必填项
- 一致性：枚举值、格式、单位、重复
- 准确性：异常值、负值、越界、逻辑错误
- 时效性：时间格式、时间范围是否合理

请严格按 JSON 格式回复，且只输出一个 JSON 对象，不要其他说明文字。格式如下：
{
  "overall_score": 0-100 的整数,
  "summary": "一段简短总体评价",
  "issues": [
    {
      "severity": "high|medium|low",
      "dimension": "完整性|一致性|准确性|时效性",
      "description": "问题描述",
      "suggestion": "改进建议",
      "sample_evidence": "可选，样本中的证据"
    }
  ]
}"""

    try:
        resp = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "请对以下核心数据进行质量检测：\n\n" + context},
            ],
            temperature=0.2,
        )
        text = (resp.choices[0].message.content or "").strip()
        # 尝试提取 JSON（可能被 markdown 包裹）
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        data = json.loads(text)
    except Exception as e:
        return AIQualityResult(
            platform_id=profile.platform_id,
            platform_name=profile.platform_name,
            table_name=profile.table_name,
            overall_score=0,
            summary=f"AI 检测调用失败: {e}",
            issues=[],
            raw_ai_response={"error": str(e)},
        )

    return AIQualityResult(
        platform_id=profile.platform_id,
        platform_name=profile.platform_name,
        table_name=profile.table_name,
        overall_score=float(data.get("overall_score", 0)),
        summary=str(data.get("summary", "")),
        issues=_parse_issues(data.get("issues")),
        raw_ai_response=data,
    )
