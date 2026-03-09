"""借助 AI 生成数据质量报告正文。"""
import os
from typing import Any

from openai import OpenAI

from .ai_quality_detector import AIQualityResult


def _get_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not api_key:
        raise ValueError("请设置环境变量 OPENAI_API_KEY 或 OPENAI_KEY")
    return OpenAI(api_key=api_key, base_url=base_url if base_url else None)


def _results_to_text(results: list[AIQualityResult]) -> str:
    parts = []
    for r in results:
        parts.append(f"## {r.platform_name} - {r.table_name}")
        parts.append(f"- 综合得分: {r.overall_score}")
        parts.append(f"- 总体评价: {r.summary}")
        for i, q in enumerate(r.issues, 1):
            parts.append(f"  {i}. [{q.severity}] {q.dimension}: {q.description}")
            parts.append(f"     建议: {q.suggestion}")
        parts.append("")
    return "\n".join(parts)


def generate_ai_report_content(
    results: list[AIQualityResult],
    title: str = "核心数据质量检测报告",
) -> str:
    """
    根据各平台 AI 检测结果，用 AI 生成一份完整的报告正文（Markdown）。
    """
    client = _get_client()
    input_summary = _results_to_text(results)

    system_prompt = """你是一名数据治理与数据质量报告撰写专家。用户会提供多张表/多个平台的数据质量检测结果（含得分、问题列表）。
请基于这些结果，生成一份简洁、专业的「数据质量检测报告」正文，使用 Markdown 格式。
要求：
1. 包含报告标题、检测范围说明、总体结论。
2. 按平台/表分别总结得分与主要问题，并给出优先改进建议。
3. 语言简洁、条理清晰，适合给业务与数据团队阅读。
4. 只输出报告正文本身，不要输出“以下是报告”等前缀。"""

    try:
        resp = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"报告标题请使用：{title}\n\n检测结果如下：\n\n{input_summary}"},
            ],
            temperature=0.3,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        return f"# {title}\n\n报告生成失败: {e}\n\n原始检测摘要：\n\n{input_summary}"
