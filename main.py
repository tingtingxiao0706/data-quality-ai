"""
主入口：加载多平台核心数据 → AI 质量检测 → AI 生成报告 → 输出 HTML。
使用 Mock 数据时可直接运行；调用 AI 前请设置 OPENAI_API_KEY（或 .env）。
支持 --demo：不调用 AI，使用 Mock 检测结果生成报告，便于本地验证流程。
"""
import argparse
import sys
from pathlib import Path

# 确保可导入 src
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

from src.platforms import get_all_adapters
from src.ai_quality_detector import run_ai_quality_check, AIQualityResult, QualityIssue
from src.ai_report_generator import generate_ai_report_content
from src.report_renderer import render_report_html, render_report_markdown


def _mock_results_for_demo():
    """Demo 模式：返回模拟的 AI 检测结果，不调用 API。"""
    return [
        AIQualityResult(
            platform_id="ecommerce_orders",
            platform_name="电商订单平台",
            table_name="orders",
            overall_score=72,
            summary="存在空 user_id、负金额与少量异常状态，建议清洗与约束校验。",
            issues=[
                QualityIssue("high", "完整性", "user_id 存在空值", "对 user_id 做非空约束或上游补全", "样本中有 null"),
                QualityIssue("high", "准确性", "amount 存在负值", "校验订单金额非负或标记为退款", "存在负数金额"),
                QualityIssue("medium", "一致性", "status 含非常规枚举", "统一状态枚举并校验", "pending 等"),
            ],
        ),
        AIQualityResult(
            platform_id="user_events",
            platform_name="用户行为埋点平台",
            table_name="events",
            overall_score=68,
            summary="时间格式异常、event_type 存在未知类型，需规范埋点与时间格式。",
            issues=[
                QualityIssue("high", "时效性", "timestamp 存在非法格式", "统一 ISO8601 或时间戳", "invalid-date"),
                QualityIssue("medium", "一致性", "event_type 含 unknown_event", "收敛为标准事件类型", "unknown_event"),
                QualityIssue("low", "完整性", "page 存在空值", "关键事件建议必填 page", ""),
            ],
        ),
        AIQualityResult(
            platform_id="inventory",
            platform_name="库存/商品平台",
            table_name="inventory",
            overall_score=65,
            summary="存在空 SKU、负库存与重复 SKU，影响库存一致性。",
            issues=[
                QualityIssue("high", "完整性", "sku 存在空值", "SKU 必填并做唯一约束", ""),
                QualityIssue("high", "准确性", "quantity 存在负库存", "禁止负库存或拆分为在库/预占", ""),
                QualityIssue("medium", "一致性", "sku 存在重复", "同一 SKU 按仓库去重或合并", ""),
            ],
        ),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="核心数据质量检测与报告（AI 驱动）")
    parser.add_argument("--demo", action="store_true", help="不调用 AI，使用 Mock 检测结果生成报告")
    parser.add_argument("--markdown-only", action="store_true", help="仅生成 Markdown 报告，不生成 HTML")
    args = parser.parse_args()

    title = "核心数据质量检测报告"
    out_dir = Path(__file__).parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_html_path = out_dir / "data_quality_report.html"
    report_md_path = out_dir / "data_quality_report.md"

    if args.demo:
        print("Demo 模式：使用 Mock 检测结果，不调用 AI。")
        results = _mock_results_for_demo()
        report_md = (
            "# 核心数据质量检测报告\n\n"
            "## 检测范围\n"
            "本报告基于 Mock 数据与模拟检测结果生成，涵盖：电商订单、用户行为埋点、库存三个平台核心表。\n\n"
            "## 总体结论\n"
            "三张核心表均存在完整性、一致性或准确性问题，建议优先处理高严重级问题（空主键、负金额、负库存、非法时间格式），"
            "并统一枚举与格式规范。\n\n"
            "## 分平台摘要\n\n"
            "### 电商订单平台 — orders\n"
            "- **得分**: 72  \n"
            "- **主要问题**: user_id 空值、amount 负值、status 枚举不一致。  \n"
            "- **建议**: 上游补全 user_id，金额做非负校验，统一订单状态枚举。\n\n"
            "### 用户行为埋点平台 — events\n"
            "- **得分**: 68  \n"
            "- **主要问题**: timestamp 非法格式、event_type 含未知类型、page 空值。  \n"
            "- **建议**: 时间统一 ISO8601，收敛 event_type，关键事件必填 page。\n\n"
            "### 库存/商品平台 — inventory\n"
            "- **得分**: 65  \n"
            "- **主要问题**: sku 空值、quantity 负库存、sku 重复。  \n"
            "- **建议**: SKU 必填与唯一约束，库存非负或拆分为在库/预占，按仓库去重。\n"
        )
    else:
        adapters = get_all_adapters()
        results = []
        for adapter in adapters:
            print(f"加载核心数据: {adapter.platform_name} - {adapter.platform_id}")
            profile = adapter.load_core_data()
            print(f"  行数: {profile.row_count}, 列: {profile.column_count}")
            print(f"  运行 AI 质量检测...")
            result = run_ai_quality_check(profile)
            results.append(result)
            print(f"  得分: {result.overall_score}, 问题数: {len(result.issues)}")

        print("生成 AI 报告正文...")
        report_md = generate_ai_report_content(results, title=title)

    if not args.markdown_only:
        print("渲染 HTML 报告...")
        render_report_html(report_md, results, report_html_path, title=title)
        print(f"HTML 报告已生成: {report_html_path.absolute()}")

    print("生成 Markdown 报告...")
    render_report_markdown(report_md_path, results, title=title, include_ai_summary=True, report_md=report_md)
    print(f"Markdown 报告已生成: {report_md_path.absolute()}")


if __name__ == "__main__":
    main()
