# 富途控股经营看板 v2 方案：老板视角 / 投资人视角

> 约束：保留当前 `index.html` 与 `qdata.json` 不动；新版方案与后续实现放在当前目录下的 `v2-proposal/` 或后续 `v2/` 子目录。

## 0. 核心结论

新版看板建议采用「总-分-总」结构：

1. **总览**：先用一张经营驾驶舱回答本期经营是否健康。
   - 收入核心：`Revenue = PC × ARPU`
   - 成本核心：`CAC = Sales & Marketing Expense / Net New PC`
   - 老板真正要看的是：新增 PC 是否买得划算、ARPU 是否提升、CAC 是否可控、经营杠杆是否兑现。
2. **分解**：分别拆收入与成本。
   - 收入拆解：PC 走势、ARPU 走势、收入结构、AUM、交易活跃、利息敏感性。
   - 成本拆解：CAC、销售费用率、研发费用率、管理费用率、收入成本率、经营杠杆。
3. **总结**：回到经营判断。
   - 本期增长是靠 PC 还是 ARPU？
   - CAC 是否侵蚀了 ARPU 与利润率？
   - 下一季度最该盯哪 3 个信号？

---

## 1. 信息架构

```text
富途控股经营看板 v2
├── 顶部控制区
│   ├── 视角切换：老板视角 / 投资人视角
│   ├── 周期切换：季度 / 年度
│   ├── 最新期选择：Latest / 指定 period
│   └── 数据源状态：OpenAPI / SEC / IR / 派生计算
│
├── 老板视角
│   ├── 总：经营总览
│   ├── 分：收入拆解
│   ├── 分：成本拆解
│   └── 总：最新经营结论
│
└── 投资人视角
    ├── 总：投资摘要
    ├── 分：成长性
    ├── 分：盈利质量
    ├── 分：现金流与资产负债表
    ├── 分：股东回报与估值
    └── 总：投资结论与风险
```

---

## 2. 老板视角：总览页设计

### 2.1 总览核心公式

老板视角总览建议只放两条主线：

```text
收入健康度 = PC × ARPU
成本健康度 = CAC + 费用率 + 经营杠杆
```

其中：

```text
PC = Paying Clients / 入金客户数
ARPU = Total Revenue / Average PC
CAC = Sales & Marketing Expense / Net New PC
```

更精细时：

```text
ARPU
= 佣金 ARPU + 利息 ARPU + 其他 ARPU
= 交易佣金及手续费收入 / PC
+ 利息收入 / PC
+ 其他收入 / PC
```

### 2.2 首屏 KPI 卡片

老板视角首屏建议 8 张卡：

| 卡片 | 指标 | 目的 |
|---|---|---|
| 1 | Total Revenue | 当前收入体量 |
| 2 | Revenue YoY / QoQ | 增长速度 |
| 3 | PC | 客户规模 |
| 4 | Net New PC | 新增动能 |
| 5 | ARPU | 单客变现能力 |
| 6 | CAC | 获客成本 |
| 7 | CAC / ARPU | 获客回收压力 proxy |
| 8 | Operating Margin / Net Margin | 经营杠杆结果 |

### 2.3 总览主图：PC × ARPU × CAC 四象限

建议在总览里放一张「经营状态四象限」：

```text
             ARPU 上升
                ↑
   低质扩张      │      最优状态
 CAC 上升        │      PC 增长 + ARPU 上升 + CAC 可控
 ────────────────┼──────────────→ PC 增长
   危险收缩      │      规模扩张但变现待观察
                ↓
             ARPU 下降
```

但实际业务判断要加入 CAC：

| 状态 | PC | ARPU | CAC | 经营判断 |
|---|---:|---:|---:|---|
| 高质量增长 | ↑ | ↑ | 稳/降 | 最健康 |
| 投入换增长 | ↑ | 稳/降 | ↑ | 看新客质量和后续 ARPU |
| 变现驱动 | 稳/降 | ↑ | 稳 | 存量经营有效，但增长可能放缓 |
| 低质扩张 | ↑ | ↓ | ↑ | 警报，烧钱买低质客户 |
| 周期承压 | ↓ | ↓ | 稳/升 | 需查市场 beta、利率、监管 |

### 2.4 总览一句话判断模板

```text
本期经营判断：
收入增长由【PC增长 / ARPU提升 / 两者共同】驱动；
CAC 较上期【上升/下降】X%，CAC/ARPU 为 X，说明获客投入【更划算/变贵但仍可接受/开始侵蚀利润】；
经营利润率为 X%，较去年同期变化 X pct，经营杠杆【增强/减弱】。
下一期重点盯：PC净增、ARPU、CAC、利息收入占比。
```

---

## 3. 收入拆解：PC 与 ARPU 是主线

### 3.1 收入页结构

```text
收入拆解
├── 1. Revenue = PC × ARPU
├── 2. PC 走势：期末 PC、净新增 PC、PC YoY/QoQ
├── 3. ARPU 走势：季度 ARPU、年度 ARPU、TTM ARPU
├── 4. ARPU 结构：佣金 ARPU / 利息 ARPU / 其他 ARPU
├── 5. AUM 与户均资产：ARPU 的资产底座
└── 6. 收入结构：佣金 / 利息 / 其他
```

### 3.2 PC 走势

PC 指标建议同时看三个口径：

| 指标 | 公式 | 展示方式 |
|---|---|---|
| 期末 PC | 官方披露 paying clients | 折线图 |
| 净新增 PC | 本期 PC - 上期 PC，或官方披露 | 柱状图 |
| PC YoY / QoQ | 本期 PC / 对应期 PC - 1 | 趋势线 |

展示建议：

1. 年度：2019–最新年度 PC 年末数 + 年净新增。
2. 季度：上市以来逐季 PC + 单季净新增。
3. 最新卡片：是否高于全年指引节奏。

### 3.3 ARPU 走势

ARPU 是本次新版看板必须补强的核心。

基础公式：

```text
Quarterly ARPU = Quarterly Revenue / Average PC
Annual ARPU = Annual Revenue / Average PC
TTM ARPU = TTM Revenue / Average PC
Average PC = (期初 PC + 期末 PC) / 2
```

如果期初 PC 缺失，可降级使用：

```text
ARPU proxy = Revenue / Ending PC
```

但必须在数据源里标注口径：`average_pc` 或 `ending_pc_proxy`。

### 3.4 ARPU 结构拆解

```text
Total ARPU
= Commission ARPU
+ Interest ARPU
+ Other ARPU
```

公式：

```text
Commission ARPU = Brokerage Commission and Handling Charge Income / Average PC
Interest ARPU = Interest Income / Average PC
Other ARPU = Other Income / Average PC
```

老板看点：

| 现象 | 解释 |
|---|---|
| PC ↑、ARPU ↑ | 高质量增长，新客质量好或市场活跃 |
| PC ↑、ARPU ↓ | 可能海外低资产新客拉低均值，需看 CAC |
| PC 稳、ARPU ↑ | 存量客户交易/AUM/利息变现增强 |
| ARPU ↑但主要来自利息 | 需警惕降息周期回撤 |
| 佣金 ARPU ↑ | 市场交易活跃或高频客户增加 |
| 其他 ARPU ↑ | 财富管理/企业服务/增值服务可能在起量 |

### 3.5 收入核心图表

建议图表：

1. **Revenue = PC × ARPU 双轴图**
   - 柱：Revenue
   - 线 1：PC
   - 线 2：ARPU
2. **PC 净新增趋势图**
   - 柱：Net New PC
   - 线：全年指引均摊线
3. **ARPU 结构堆叠图**
   - Commission ARPU
   - Interest ARPU
   - Other ARPU
4. **收入结构 100% 堆叠图**
   - Commission / Interest / Other
5. **AUM 与户均资产图**
   - AUM
   - AUM / PC

---

## 4. 成本拆解：CAC 是老板成本端第一优先级

### 4.1 成本页结构

```text
成本拆解
├── 1. CAC 总览
├── 2. 销售费用 vs 净新增 PC
├── 3. CAC vs ARPU / 户均资产
├── 4. 成本费用结构
├── 5. 费用率趋势
└── 6. 经营杠杆
```

### 4.2 CAC 核心公式

```text
CAC = Sales & Marketing Expense / Net New PC
```

季度口径：

```text
Quarterly CAC = 本季销售营销费用 / 本季净新增 PC
```

年度口径：

```text
Annual CAC = 全年销售营销费用 / 全年净新增 PC
```

### 4.3 CAC 必须和收入核心指标联动分析

总览里不要孤立展示 CAC，要和 PC、ARPU 一起看：

```text
获客是否划算
= CAC 是否低于单客长期价值
≈ CAC / ARPU
≈ CAC / 户均资产
≈ CAC payback period
```

建议派生指标：

```text
CAC / Quarterly ARPU
CAC / Annualized ARPU
CAC Payback Period Proxy = CAC / Annualized ARPU
CAC / Average AUM per PC
Sales Efficiency = Net New PC / Sales & Marketing Expense
```

解释：

| 指标 | 老板含义 |
|---|---|
| CAC | 买一个入金客户花多少钱 |
| CAC / ARPU | 几个周期能靠收入回本 |
| CAC / Annualized ARPU | 获客回收期 proxy |
| CAC / 户均资产 | 花多少钱撬动多少客户资产 |
| S&M / Revenue | 销售投入对利润率的压力 |
| Net New PC / S&M | 销售效率 |

### 4.4 CAC 警报规则

建议看板自动打标签：

| 状态 | 规则 | 标签 |
|---|---|---|
| 健康 | PC YoY ↑，ARPU 稳/↑，CAC 稳/↓ | 高质量增长 |
| 可接受 | PC YoY ↑，ARPU 稳，CAC ↑，但 CAC/Annualized ARPU 稳定 | 投入前置 |
| 需观察 | PC ↑，ARPU ↓，CAC ↑ | 新客质量待验证 |
| 警报 | PC 净新增下降，CAC 上升，ARPU 下降 | 获客效率恶化 |
| 结构性变化 | CAC 上升但 AUM/PC 明显提升 | 高净值客户获客，需分地区验证 |

### 4.5 成本核心图表

1. **CAC 年度/季度趋势**
   - 柱：CAC
   - 线：ARPU 或 Annualized ARPU
2. **销售费用 vs 净新增 PC**
   - 柱：销售费用
   - 线：净新增 PC
3. **CAC 回收期 proxy**
   - CAC / Annualized ARPU
4. **成本费用堆叠图**
   - Revenue cost
   - R&D
   - Sales & Marketing
   - G&A
5. **费用率趋势图**
   - Cost of revenue / Revenue
   - R&D / Revenue
   - S&M / Revenue
   - G&A / Revenue
6. **经营杠杆图**
   - Revenue YoY
   - Total cost + opex YoY
   - Operating income YoY

---

## 5. 老板视角总-分-总页面结构

### 5.1 总：经营总览

```text
老板视角 / 季度

结论卡：
本期经营状态 = 高质量增长 / 投入前置 / 获客效率恶化 / 周期承压

核心公式：
Revenue = PC × ARPU
Cost Discipline = CAC + Expense Ratio + Operating Leverage

KPI：
- Revenue
- PC
- ARPU
- CAC
- CAC / Annualized ARPU
- Operating Margin
```

### 5.2 分：收入拆解

```text
收入 = PC × ARPU
├── PC：期末 PC、净新增 PC、PC YoY/QoQ
├── ARPU：总 ARPU、佣金 ARPU、利息 ARPU、其他 ARPU
├── AUM：客户资产、户均资产
└── 收入结构：佣金/利息/其他
```

### 5.3 分：成本拆解

```text
成本 = 获客成本 + 履约成本 + 组织投入
├── CAC：销售费用 / 净新增 PC
├── 履约成本：Revenue cost / Revenue
├── 研发投入：R&D / Revenue
├── 管理费用：G&A / Revenue
└── 经营杠杆：收入增速 - 费用增速
```

### 5.4 总：最新经营结论

```text
本期结论：
1. 收入：收入增长主要由 PC/ARPU 驱动。
2. PC：净新增是否高于历史均值和全年指引节奏。
3. ARPU：单客变现是否提升，提升来自佣金、利息还是其他。
4. CAC：获客成本是否上升，上升是否被 ARPU 或 AUM/PC 覆盖。
5. 利润：经营杠杆是否兑现，费用率是否被规模摊薄。
6. 下一步：最该盯 PC 质量、CAC 回收期、利息收入敏感性。
```

---

## 6. 投资人视角补充

投资人视角不建议使用老板式经营语言，而应围绕估值和股东回报：

```text
投资人视角
├── 总：投资摘要
├── 成长：Revenue / PC / AUM / ARPU
├── 盈利：毛利率 / 经营利润率 / 净利率 / EPS
├── 现金流：OCF / FCF / 现金及等价物 / 股东权益
├── 股东回报：回购 / 分红 / 股本变化
├── 估值：PE / PB / PS / 历史分位
└── 总：投资结论与风险
```

投资人视角核心问题：

| 问题 | 指标 |
|---|---|
| 增长是否可持续 | Revenue YoY、PC YoY、AUM YoY、ARPU YoY |
| 盈利是否高质量 | Net margin、Operating margin、OCF / NI |
| 资产负债表是否安全 | Cash、Equity、Liabilities |
| 是否回报股东 | Buyback amount、Dividend、Share count |
| 估值是否合理 | PE、PS、PB、历史分位 |
| 风险是否可控 | 利率、交易量、监管、CAC、海外扩张 |

---

## 7. 数据字段清单

### 7.1 OpenAPI 可拉字段

使用 Futu OpenAPI：

```bash
get_financials_statements.py US.FUTU --statement-type 1 --financial-type 10 --currency-code HKD --num 50 --json
get_financials_statements.py US.FUTU --statement-type 2 --financial-type 10 --currency-code HKD --num 50 --json
get_financials_statements.py US.FUTU --statement-type 3 --financial-type 10 --currency-code HKD --num 50 --json
get_financials_statements.py US.FUTU --statement-type 4 --financial-type 10 --currency-code HKD --num 50 --json
get_financials_revenue_breakdown.py US.FUTU --financial-type 9 --currency-code HKD --json
get_valuation_detail.py US.FUTU --valuation-type 1 --interval-type 7 --json
get_corporate_actions_buybacks.py US.FUTU --num 50 --json
get_company_operational_efficiency.py US.FUTU --currency-code HKD --num 50 --json
```

OpenAPI 主要覆盖：

- Revenue
- Cost of revenue
- Gross profit
- R&D
- Sales & marketing
- G&A
- Operating income
- Net income
- Balance sheet
- Cash flow
- Key financial ratios
- Revenue breakdown，如接口有返回
- Valuation
- Buybacks
- Operational efficiency

### 7.2 需要 SEC / IR 补齐字段

| 字段 | 来源 |
|---|---|
| PC / Paying clients | IR earnings release / 6-K / 20-F |
| Net New PC | IR 披露或由 PC 差分计算 |
| AUM / Client assets | IR earnings release / 6-K / 20-F |
| Registered users | IR / 20-F |
| Trading volume | IR earnings release |
| DART | IR，如披露 |
| Retention rate | IR，如披露 |
| 地区新增贡献 | IR 定性披露 |
| 监管一次性事项 | 6-K / 20-F / IR |
| 管理层指引 | earnings release / call transcript |

---

## 8. 数据文件建议

```text
v2-proposal/
├── futu-dashboard-v2-plan.md
└── data-schema.md

后续实现可新建：

v2/
├── index.html
├── app.js
├── styles.css
├── data/
│   ├── financial_quarterly.json
│   ├── financial_annual.json
│   ├── operating_metrics.json
│   ├── derived_metrics.json
│   ├── valuation.json
│   ├── buybacks.json
│   ├── source_manifest.json
│   └── latest_summary.json
└── scripts/
    ├── fetch_futu_openapi.py
    ├── fetch_sec_edgar.py
    ├── fetch_ir_filings.py
    ├── normalize_financials.py
    ├── derive_metrics.py
    └── build_summary.py
```

---

## 9. 实施优先级

### P0：先把框架搭对

- 不动现有 `index.html`。
- 新建 v2 页面。
- 实现老板/投资人视角切换。
- 实现季度/年度切换。
- 用现有数据先跑通 PC、ARPU、CAC 逻辑。

### P1：补齐数据链路

- OpenAPI 拉财务三大表与关键指标。
- SEC / IR 补 PC、AUM、交易量、指引、一��性事项。
- 建 `source_manifest.json`，每个核心指标可追溯。

### P2：做经营判断自动化

- 自动判断本期经营状态。
- 自动识别异常：CAC 上升、ARPU 下降、费用率上升、利息占比过高。
- 生成老板视角与投资人视角的最新总结。

### P3：做可汇报版本

- 增加一页 executive summary。
- 增加数据来源 footnote。
- 增加可截图的深色汇报版样式。

---

## 10. 不做的事

1. 不覆盖当前看板。
2. 不编造 OpenAPI / IR 没有的数据。
3. 不对分地区收入做无来源估算。
4. 不把老板视角和投资人视角混在一起。
5. 不只堆图表，必须输出结论。
