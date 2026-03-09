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
