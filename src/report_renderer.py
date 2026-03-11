"""将 AI 生成的 Markdown 报告渲染为 HTML 并写入文件。"""
from pathlib import Path
from datetime import datetime
import markdown
from jinja2 import Environment, FileSystemLoader

from .ai_quality_detector import AIQualityResult


def render_report_html(
    report_md: str,
    results: list[AIQualityResult],
    output_path: str | Path,
    title: str = "核心数据质量检测报告",
) -> Path:
    """
    将 Markdown 报告正文与检测结果汇总渲染为 HTML，写入 output_path。
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report_html_body = markdown.markdown(
        report_md,
        extensions=["tables", "fenced_code", "nl2br"],
    )

    # 汇总各平台得分与问题数，供模板使用
    summary_rows = []
    for r in results:
        high = sum(1 for i in r.issues if i.severity == "high")
        medium = sum(1 for i in r.issues if i.severity == "medium")
        low = sum(1 for i in r.issues if i.severity == "low")
        summary_rows.append({
            "platform_name": r.platform_name,
            "table_name": r.table_name,
            "score": r.overall_score,
            "issue_count": len(r.issues),
            "high": high,
            "medium": medium,
            "low": low,
        })

    templates_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(templates_dir)))
    template = env.get_template("report.html")
    html = template.render(
        title=title,
        report_html_body=report_html_body,
        summary_rows=summary_rows,
        results=results,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    output_path.write_text(html, encoding="utf-8")
    return output_path


def render_report_markdown(
    output_path: str | Path,
    results: list[AIQualityResult],
    title: str = "数据质量评估报告",
    include_ai_summary: bool = True,
    report_md: str | None = None,
) -> Path:
    """
    根据评估结果生成 Markdown 格式报告，包含概览、AI 总结和规则明细。

    参数：
        output_path: 输出文件路径
        results: 评估结果列表
        title: 报告标题
        include_ai_summary: 是否包含 AI 生成的报告正文（如果提供）
        report_md: AI 生成的报告正文（可选），如果提供则附加到报告中

    返回：
        Path 对象，指向已生成的文件
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [f"# {title}", ""]

    # 1. 生成概览表格
    lines.append("## 概览")
    lines.append("")
    lines.append("| 平台 | 表名 | 综合得分 | 问题总数 | 高 | 中 | 低 |")
    lines.append("| ---- | ---- | -------- | -------- | - | - | - |")

    total_issues = 0
    total_high = 0
    total_medium = 0
    total_low = 0
    score_sum = 0.0

    for r in results:
        high = sum(1 for i in r.issues if i.severity == "high")
        medium = sum(1 for i in r.issues if i.severity == "medium")
        low = sum(1 for i in r.issues if i.severity == "low")
        total_issues += len(r.issues)
        total_high += high
        total_medium += medium
        total_low += low
        score_sum += r.overall_score

        score_display = f"{r.overall_score:.1f}"
        lines.append(
            f"| {r.platform_name} | {r.table_name} | {score_display} | {len(r.issues)} | {high} | {medium} | {low} |"
        )

    lines.append("")
    if results:
        avg_score = score_sum / len(results)
        lines.append(f"**总体平均得分**: {avg_score:.1f}  ")
        lines.append(f"**总问题数**: {total_issues}（高:{total_high}，中:{total_medium}，低:{total_low})")
        lines.append("")

    # 2. AI 生成的报告正文（可选）
    if include_ai_summary and report_md:
        lines.append("## 详细分析")
        lines.append("")
        # 移除 AI 正文中可能重复的顶层标题，避免与主标题冲突
        body = report_md.strip()
        if body.startswith("# "):
            # 去掉第一行（标题）
            body = "\n".join(body.split("\n")[1:]).strip()
        lines.append(body)
        lines.append("")

    # 3. 规则明细：列出所有问题的详细表格
    lines.append("## 规则明细")
    lines.append("")
    lines.append("| 平台 | 表名 | 严重程度 | 质量维度 | 问题描述 | 建议措施 | 样本证据 |")
    lines.append("| ---- | ---- | -------- | -------- | -------- | -------- | -------- |")

    for r in results:
        for issue in r.issues:
            lines.append(
                f"| {r.platform_name} | {r.table_name} | {issue.severity} | {issue.dimension} | {issue.description} | {issue.suggestion} | {issue.sample_evidence} |"
            )
        if not r.issues:
            lines.append(f"| {r.platform_name} | {r.table_name} | - | - | *无质量问题* | - | - |")

    lines.append("")

    # 4. 报告生成信息
    lines.append("---")
    lines.append(f"*生成时间*: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"*报告版本*: 1.0")

    content = "\n".join(lines)
    output_path.write_text(content, encoding="utf-8")
    return output_path
