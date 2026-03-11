# 核心数据质量检测与报告（AI 驱动）

借助 **AI 能力**完成多数据平台核心数据的**质量检测**与**报告生成**：由 AI 分析数据画像并给出质量评估与改进建议，再由 AI 生成可读的报告正文，最终输出 HTML 报告。

## 功能概览

- **多平台核心数据**：通过适配器抽象不同数据源，当前内置 Mock 数据（电商订单、用户行为埋点、库存）。
- **AI 质量检测**：将各平台核心数据的画像（结构、样本、空值/统计）发给大模型，按「完整性、一致性、准确性、时效性」维度评估并返回得分与问题列表。
- **AI 报告生成**：基于检测结果，由 AI 撰写一份结构化的 Markdown 报告（总体结论、分平台总结、优先改进建议）。
- **HTML 报告**：将 Markdown 转为 HTML，并附带检测汇总表，输出到 `output/data_quality_report.html`。
- **Markdown 报告**：直接输出 Markdown 格式报告（含概览表格与规则明细），便于版本管理与查看，输出到 `output/data_quality_report.md`。

## 环境要求

- Python 3.10+
- 可用的 OpenAI 兼容 API（OpenAI / 国内中转等），用于质量检测与报告生成

## 安装与配置

**1. 创建并激活虚拟环境（推荐）**

```bash
cd data-quality-ai
python -m venv .venv
```
若本机使用 `py` 启动 Python，可改为：`py -m venv .venv`。

激活虚拟环境：

- **Windows (PowerShell)**：`.\.venv\Scripts\Activate.ps1`
- **Windows (CMD)**：`.venv\Scripts\activate.bat`
- **Linux / macOS**：`source .venv/bin/activate`

**2. 安装依赖**

```bash
pip install -r requirements.txt
```

**3. 复制环境变量示例并填入 API Key**


```bash
copy .env.example .env
# 编辑 .env，设置 OPENAI_API_KEY，可选 OPENAI_BASE_URL、OPENAI_MODEL
```

`.env` 示例：

```env
OPENAI_API_KEY=sk-xxx
# OPENAI_BASE_URL=https://api.openai.com/v1
# OPENAI_MODEL=gpt-4o-mini
```

## 运行

在项目根目录执行：

```bash
python main.py
```

若未配置 `OPENAI_API_KEY`，可先使用 **Demo 模式** 验证流程（不调用 AI，使用内置 Mock 检测结果生成报告）：

```bash
python main.py --demo
```

流程：加载各平台 Mock 核心数据 → 逐平台调用 AI 做质量检测 → 调用 AI 生成报告正文 → 同时生成 HTML 和 Markdown 报告，分别写入：
- `output/data_quality_report.html`
- `output/data_quality_report.md`

支持 `--markdown-only` 参数仅生成 Markdown 报告（跳过 HTML 渲染）。

## 项目结构

```
data-quality-ai/
├── .venv/                  # 虚拟环境（可选，已加入 .gitignore）
├── main.py                 # 主入口
├── requirements.txt
├── .env.example
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── platforms/          # 数据平台适配器与 Mock 数据
│   │   ├── __init__.py     # CoreDataProfile、BasePlatformAdapter、get_all_adapters
│   │   ├── ecommerce_orders.py
│   │   ├── user_events.py
│   │   └── inventory.py
│   ├── ai_quality_detector.py   # AI 质量检测（得分 + 问题列表）
│   ├── ai_report_generator.py   # AI 生成报告正文（Markdown）
│   ├── report_renderer.py       # 渲染 HTML 报告
│   └── templates/
│       └── report.html
└── output/
    ├── data_quality_report.html   # 生成的 HTML 报告
    └── data_quality_report.md     # 生成的 Markdown 报告
```

## Mock 数据说明

- **电商订单**：订单 ID、用户、渠道、金额、状态、时间；含少量空值、负金额、异常值。
- **用户行为埋点**：事件 ID、用户、事件类型、时间、页面；含空值、非法时间、非常规 event_type。
- **库存**：SKU、仓库、数量、更新时间；含空 SKU、负库存、重复 SKU。

用于验证「AI 能否从样本与统计中发现这些问题并给出建议」。

## 扩展

- **新数据平台**：在 `src/platforms/` 下新增适配器类，实现 `BasePlatformAdapter`，并在 `get_all_adapters()` 中注册；可从 CSV/DB/API 加载真实核心数据并封装为 `CoreDataProfile`。
- **更换模型**：通过环境变量 `OPENAI_MODEL` 指定其他模型。
- **报告格式**：可在 `report_renderer.py` 中增加 PDF 等输出（如配合 weasyprint）。

## 许可

MIT
