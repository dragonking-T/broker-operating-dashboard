# 富途经营看板 v2 — 数据重构方案

## 一、诊断：GPT 版为什么"数据错乱"

我把 `dashboard_data.js`（看板实际渲染的数据）和 `futu_financial_db.json`（PDF 解析产物）逐项对照了本地财报 PDF 原文和富途 OpenAPI，根因很明确：

**PDF 多列利润表解析取错了列。** 富途财报表格每行有 6 列（本季 / 去年同季 / 本季USD / 本年累计 / 去年累计 / 累计USD）。GPT 的解析器在生成**年度**记录时，把"佣金/利息/其他收入、总成本、经营利润"误取成了 **Q4 单季列**而不是**全年累计列**。

已核实的错误（dashboard 渲染值 vs 财报真值，单位亿港元）：

| 年 | 字段 | 看板显示 | 财报真值 | 误差 |
|----|------|---------|---------|------|
| 2023 | 总成本 | 4.33 | 15.36 | −72% |
| 2023 | 经营利润 | 10.24 | 50.08 | −80% |
| 2024 | 总成本 | 7.76 | 24.45 | −68% |
| 2024 | 经营利润 | 22.17 | 66.22 | −67% |
| 2025 | 总成本 | 7.29 | 29.42 | −75% |
| 2025 | 经营利润 | 41.47 | 140.81 | −71% |
| 2021 | 总成本 | 2.17 | 12.06 | −82% |

> 收入 / 净利 / 收入结构(mix) 因为用**百分比**存储、且总收入取对了，所以恰好正确——这掩盖了成本侧的系统性错误，导致"经营杠杆""成本纪律"整块图表全错。

**次要问题**：`futu_financial_db.json` 里年度记录的 `commission_revenue_mn` 等直接是 Q4 单季值（更乱）；两份数据文件口径不一致；毛利率有几处 1–2pct 小误差；header 写 `03588.HK`（富途在美股 NASDAQ:FUTU，港股代码是 09999.HK，03588 是错的）。

**结论**：分析框架（经营飞轮 / 经营纪律 / 老板视角 vs 投资人视角）是好的，要保留；**烂在数据管线**——手写 PDF 解析没有校验。修复方向是把 P0 数据源换成 Futu OpenAPI（已验证返回权威值），PDF 降为兜底且强制双校验。

## 二、已验证的事实（本次实测）

- OpenD 在 `127.0.0.1:11111` 运行中，`futu-api 10.06`，`~/.claude/skills/futuapi` 脚本可用。
- **OpenAPI 对 FUTU 返回权威财务数据**：FY2025 营收 22,846.9M ✓、经营利润 14,080.6M ✓、净利 11,301.9M ✓，且带 YoY、审计意见、会计准则。覆盖利润表 / 资产负债表 / 现金流 / 关键指标 / 主营构成(业务+地区维度) / 估值(PE/PB/PS + 历史 + 分位) / 经营效率(员工数/人均) / 分红。
- **同业券商覆盖度已验证**：TIGR(2016–2025)、IBKR(2014–2025)、HOOD(2019–2025)、SCHW(2014–2025) 均可拉年报+季报。SCHW 是银行系，利润表字段结构不同，需按行业做字段映射。
- **OpenAPI 不提供的**：券商运营指标——Funded Accounts、Client Assets(AUM)、Net New AUM、Trading Volume、Margin Balance、CAC。这些只在财报 PDF / 业绩会披露里，需单独提取。回购(buyback)接口只支持港股/A股，美股 FUTU 需从 PDF 提取。

## 三、目标架构

遵循已有 `docs/data-architecture-v2.md` 的分层思想（它设计对了，只是没落地），落成可运行的管线：

```
Security Master (companies.json)         ← 公司注册表 + 行业 + ticker + 数据源配置
        │
   build/ 构建脚本 (Python, 连 OpenD)
        │
   ┌────┴─────────────────────────┐
   │ P0 Futu OpenAPI               │  利润表/资产负债/现金流/主营构成/估值/经营效率
   │ P3 本地 PDF 提取 (仅富途)      │  运营指标 funded/AUM/trading/margin + buyback
   └────┬─────────────────────────┘
        │  规范化 + 单位统一 + 交叉校验 + 打 confidence/source 标签
        ▼
   data/companies/<TICKER>.json    ← 每公司一个静态 JSON（通用 schema + 行业专属块）
   data/companies/index.json       ← 公司列表（供切换器）
   data/quality/<TICKER>.report.json ← 数据质量报告（校验结果、缺失项、冲突项）
        │
        ▼
   index.html  ← 读静态 JSON，顶部加"公司切换器"，其余沿用现有视图框架
```

### 通用 JSON schema（每公司一份）

```jsonc
{
  "meta": { "ticker": "US.FUTU", "display": "富途控股",
            "industry": "broker", "currency": "HKD",
            "listing": "NASDAQ:FUTU", "hk_listing": "09999.HK",
            "generated_at": "...", "sources": [...] },
  "income":   { "annual": [...], "quarterly": [...] },   // 通用三大表，字段来自 OpenAPI
  "balance":  { "annual": [...], "quarterly": [...] },
  "cashflow": { "annual": [...], "quarterly": [...] },
  "valuation": { "pe": {...}, "pb": {...}, "ps": {...}, "history": [...] },
  "revenue_breakdown": { "by_business": [...], "by_region": [...] },
  "efficiency": [...],                                    // 员工数 / 人均营收利润
  "industry": {                                           // ← 行业专属块，券商放这里
     "type": "broker",
     "operational": [ { "period":"2025", "funded_accounts_wan":336.5,
                        "client_assets_bn_hkd":1233.0, "trading_volume_tn_hkd":14.68,
                        "margin_balance_bn_hkd":67.7, "cac_hkd":2075,
                        "source":"pdf:FY2025", "confidence":"verified" }, ... ],
     "buyback": [...]
  },
  "derived": { ... }   // ARPU / AUM_per_PC / take_rate 等派生指标，构建时算好并标注公式
}
```

- 非券商行业（如以后加腾讯）`industry.type` 换成别的，`operational` 换成该行业指标集，**看板按 `industry.type` 决定渲染哪些专属模块**——这就是"不同行业不同数据类型单独存放"。

### 每个指标的溯源与置信度

每个数值字段配 `source`（`openapi` / `pdf:<file>` / `derived`）和 `confidence`：
- `verified`：OpenAPI 值，或 PDF 值与 OpenAPI/其他来源交叉校验一致（差异 <1%）。
- `single_source`：只有一个来源（如 PDF 运营指标），无法交叉校验。
- `conflict`：多来源冲突，构建脚本报警并在质量报告里列出，看板打黄标。

## 四、数据准确性保证（你的核心诉求）

**券商运营指标（PDF 提取）走强制双校验**：

1. **提取**：脚本从 `Financial Results/*.txt`（已 pdftotext 好）用带列锚点的正则提取，明确区分"本季列"和"累计列"——这正是 GPT 出错处，重点防御。
2. **校验 1（内部勾稽）**：`佣金+利息+其他 == 总收入`（±1%）；`毛利率 == 毛利/收入`；`净利率 == 净利/收入`；`4 个季度之和 ≈ 全年`（±2%，季节性容差）。
3. **校验 2（跨源比对）**：PDF 提取的收入/利润/成本 **必须与 OpenAPI 同期值比对**，差异 >1% 则标 `conflict` 并停下报错，不静默采用。运营指标（OpenAPI 没有的）则与业绩会牛牛原文里的数字做二次核对。
4. 任何校验不过的字段**宁可标缺失/待核**，绝不编数——沿用现有看板"待接入/待披露"的诚实惯例。
5. 构建结束输出 `data/quality/<TICKER>.report.json` + 终端摘要（X 项 verified / Y 项 single_source / Z 项 conflict），你一眼能看到哪里可信、哪里要人工复核。

同业券商：**只用 OpenAPI**（FUTU/TIGR/IBKR/HOOD/SCHW 全部能到 2019 甚至更早），不做 PDF 提取；运营指标 OpenAPI 没有就留空，看板显示"该公司未接入运营指标"。（符合你"API 有的拉全，没有的才 PDF、且同业只近 5 年"的要求。）

## 五、看板改造（index.html）

保留现有全部分析框架和视图，只做必要改造：

1. **公司切换器**：header 加下拉/分段选择器，读 `data/companies/index.json`，切换时加载对应 `<TICKER>.json` 重渲染。URL 支持 `?ticker=US.FUTU`。
2. **行业自适应**：`industry.type==='broker'` 才显示"增长飞轮/CAC/AUM/交易量"等券商模块；非券商隐藏并显示通用财务模块。同业券商无运营指标时，飞轮模块显示"未接入"占位。
3. **数据源 & 置信度可视化**：每个 KPI/图表的 `?` tooltip 里补 `数据源 + confidence`；`conflict`/`single_source` 项加小黄点提示。
4. **修正 header**：`03588.HK` → `NASDAQ:FUTU · 09999.HK`。
5. **数据全部改为从新 JSON 读**，删掉 index.html 里内联的 `let annual=[...]`/`let quarterly=[...]` 兜底硬编码（那份也是错的，留着危险）。

## 六、交付物与目录

```
v2/
├── build/
│   ├── fetch_openapi.py       # 连 OpenD 拉 5 家公司三大表/估值/主营/效率
│   ├── extract_futu_pdf.py    # 富途运营指标 PDF 提取（带列锚点 + 勾稽校验）
│   ├── validate.py            # 跨源双校验，产出 confidence 标签
│   ├── build.py               # 编排：fetch → extract → validate → 写 JSON + 质量报告
│   └── companies.json          # 公司注册表（ticker/行业/数据源配置）——加公司只改这里
├── data/
│   ├── companies/US.FUTU.json  ... US.TIGR/IBKR/HOOD/SCHW.json
│   ├── companies/index.json
│   └── quality/*.report.json
└── index.html                  # 改造后：公司切换 + 行业自适应 + 读新 JSON
```

保留旧 `futu_financial_db.json` / `dashboard_data.js` 作历史参考（标记 deprecated），不删，避免破坏你现有引用。

## 七、执行顺序

1. 写 `companies.json` + `fetch_openapi.py`，拉通 5 家 OpenAPI 数据（含富途历史全量、同业 2019+）。
2. 写 `extract_futu_pdf.py`，从 30 份财报文本提取富途运营指标，跑内部勾稽校验。
3. 写 `validate.py`：PDF↔OpenAPI 跨源比对，生成 confidence 与质量报告。
4. 写 `build.py` 编排，生成 `data/companies/*.json` + `index.json` + 质量报告。
5. **人工核对质量报告**（你我一起看 conflict 项），确认富途数据 100% 对齐财报。
6. 改造 `index.html`：公司切换器 + 行业自适应 + 读新 JSON + 修 header。
7. 用 OpenAPI + 财报 PDF 抽样复核关键年份/季度，确认渲染无误。

## 八、需要你拍板的点

- 同业券商已选定：TIGR / IBKR / HOOD / SCHW（全 OpenAPI）。
- 富途运营指标能否接受"PDF 提取 + 与 OpenAPI 收入侧交叉校验 + 与牛牛业绩会原文二次核对"作为准确性保证——OpenAPI 本身不含这些字段，PDF 是唯一结构化来源。
- Python 依赖：构建脚本只用 `futu`(已装) + 标准库，注册表用 `companies.json`，不引入新依赖。
