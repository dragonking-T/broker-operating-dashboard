# 券商经营看板 · Broker Operating Dashboard

> 以**经营飞轮**视角分析互联网券商的经营质量，多公司可切换、多币种可换算。
> 数据以 **Futu OpenAPI** 为权威主源，辅以各公司 **SEC/IR 公开披露**与**财报文档**，每个指标可溯源。

**在线看板**：见本仓库 GitHub Pages（`index.html` → `v2/index.html`）。
**更新日期**：随构建自动写入看板顶部“更新日期”徽标。

---

## 这是什么

一个把券商季度/年度经营数据组织成「经营飞轮」叙事的单页看板：

```
客户规模(Funded Accounts) → 客户资产(AUM) → 交易/融资活跃 → 收入结构 → 经营杠杆(利润)
```

覆盖 5 家可切换公司，全部为可比的互联网/折扣券商：

| 公司 | 代码 | 财务数据 | 运营指标(账户/客户资产) | 覆盖 |
|------|------|----------|--------------------------|------|
| 富途控股 | US.FUTU | Futu OpenAPI | 财报 PDF 提取 | 2019– |
| 老虎证券 UP Fintech | US.TIGR | Futu OpenAPI | SEC 6-K 提取 | 2019– |
| 盈透证券 Interactive Brokers | US.IBKR | Futu OpenAPI | SEC 8-K 提取 | 2009– |
| Robinhood | US.HOOD | Futu OpenAPI | SEC 8-K + S-1 提取 | 2019– |
| 嘉信理财 Charles Schwab | US.SCHW | Futu OpenAPI | SEC 8-K 提取 | 2021– |

### 核心特性

- **经营飞轮 + 单位经济学**：Funded Accounts / AUM / 交易量 / 融资余额，以及对标富途投资者日的 **ROCA / EOCA**（客户资产收入率 / 费用率，bps）与净利差。
- **多公司切换**：顶部一键切换，行业自适应——无运营指标的公司自动隐藏飞轮相关图并给出说明，不空图误导。
- **多币种换算**：HKD / USD / CNY，汇率由 OpenAPI 实测反推（全期统一口径），比率类指标换币不变。
- **财报数据总览表** + **自动经营点评**（趋势 + 最新周期），随公司/周期/币种动态更新。
- **数据可溯源**：每个数值标注来源（OpenAPI / SEC / 财报）与置信度；校验不通过的字段显示“—”，**绝不编造**。

---

## 数据来源与准确性

数据源优先级（严格遵循）：

1. **P0 Futu OpenAPI**（权威）：利润表 / 资产负债表 / 现金流 / 主营构成 / 估值(PE·PB·PS) / 经营效率。5 家公司统一走此源。
2. **P2/P3 公开披露兜底**（OpenAPI 不含的券商运营指标）：
   - 富途：本地财报 PDF 的 Operational Highlights 提取。
   - 同业：**SEC EDGAR** 各公司 8-K / 6-K 的业绩 exhibit（Funded Customers / Customer accounts / Active brokerage accounts / Client assets / Net deposits 等），逐点带 `source_url`。

### 双校验

- **内部勾稽**：毛利 = 收入 − 成本；净利率合理性；四季度之和 ≈ 全年。
- **跨源比对**：PDF/披露的收入侧与 OpenAPI 同期比对，差异 >1% 标 `conflict` 并在质量报告中列出。
- 每次构建产出 `v2/data/quality/<TICKER>.report.json` 质量报告 + 终端摘要（verified / single_source / conflict 计数）。

> 背景：早期由 GPT 生成的版本因“PDF 多列利润表取错列（Q4 当成全年）”导致成本/经营利润偏差 60–82%；本项目改为 OpenAPI 优先 + 强制校验后，富途年度关键科目已与 30 份财报 PDF 逐项核对 **0 误差**。诊断见 `v2/docs/REBUILD-PLAN.md`。

### 口径说明（重要）

不同公司运营指标口径不完全一致，看板 tooltip 均已标注，**不强行拉齐**：
- Robinhood：客户资产 2024 及以前为 AUC，2025 起改为 Total Platform Assets（含 TradePMR）。
- 老虎：Total account balance 含融资；funded = customers with deposits。
- 嘉信：Active brokerage accounts / Total client assets（含财富管理）。
- 币种换算用当前汇率套全历史，历史年份的绝对值仅供比较、非当年官方披露值。

---

## 目录结构

```
company-dashboard/
├── README.md                     # 本文件
├── index.html                    # 根重定向 → v2/index.html（供 GitHub Pages）
├── v2/
│   ├── index.html                # 看板主页面（单文件前端，Chart.js）
│   ├── data/
│   │   ├── dashboard_db.js        # 前端加载的合并数据包（window.DASHBOARD_DB）
│   │   ├── companies/<T>.json     # 每公司规范化数据
│   │   ├── companies/index.json   # 公司注册（切换器）
│   │   ├── quality/<T>.report.json# 数据质量报告
│   │   └── raw/                    # OpenAPI / 提取器原始产物（可溯源）
│   ├── build/                     # 数据管线（Python，标准库 + futu-api）
│   │   ├── companies.json          # 公司注册表（加公司改这里）
│   │   ├── fetch_openapi.py        # 拉 OpenAPI 三大表/主营/估值/效率 + 汇率
│   │   ├── extract_futu_pdf.py     # 富途运营指标（财报文本）
│   │   ├── extract_{hood,tigr,ibkr,schw}.py  # 同业运营指标（SEC）
│   │   ├── validate.py / fieldmap.py         # 校验 / 字段映射
│   │   ├── build.py                # 编排：规范化→校验→产出 JSON + bundle
│   │   └── README.md               # 管线详细说明
│   └── docs/                       # 架构、重构方案、管理层思维分析
└── (source-docs / Financial Results：本地财报原文，因版权不纳入公开仓库)
```

---

## 本地重建数据

前置：Futu OpenD 运行在 `127.0.0.1:11111`，`futu-api` 已安装。

```bash
cd v2
python3 build/fetch_openapi.py       # 5 家 OpenAPI + 汇率（约 3–5 分钟，受限速）
python3 build/extract_futu_pdf.py    # 富途运营指标（需本地财报文本）
python3 build/extract_hood.py        # 同业运营指标（SEC，联网）
python3 build/extract_tigr.py
python3 build/extract_ibkr.py
python3 build/extract_schw.py
python3 build/build.py               # 生成 data/companies/*.json + data/dashboard_db.js
open index.html                      # 或部署到静态托管
```

看板为纯静态页面，`file://` 直接打开即可（数据打进 `dashboard_db.js`，无需服务端）。

## 加入新公司

在 `v2/build/companies.json` 增加一条（ticker / 行业 / 报告币），重跑管线即可；OpenAPI 覆盖的公司无需额外工作，需要运营指标的按 `extract_*.py` 模式新增一个提取器。

---

## 免责声明

本项目为**内部经营分析工具**，仅使用公开数据（Futu OpenAPI、SEC EDGAR、公司 IR）。所有数值以各公司官方披露为准，看板派生指标（如 ROCA/EOCA、汇率换算历史值）仅供分析参考，**不构成投资建议**。各公司名称与商标归其各自所有者。
