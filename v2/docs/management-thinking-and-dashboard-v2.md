# 富途管理层经营思维与 v2 看板优化

> 目标：先读管理层自己的表达，再决定看板怎么搭。新版看板要突出“公司当前好的地方”，也要明确“当前核心问题”。

## 0. 一句话结论

富途当前不是简单的“收入增长故事”，而是一个更强的经营飞轮正在形成：

```text
全球化获客
→ 客户资产沉淀
→ 交易 / 融资 / 财富管理活跃
→ 多元收入结构
→ 经营杠杆释放
→ 回购与股东回报
```

因此，老板视角看板首页应从 **Funded Accounts、Client Assets、Trading Volume、Margin Balance、CAC、Operating Margin** 这些管理层反复先讲的指标展开；`Revenue = PC × ARPU` 应作为收入质量拆解模块，而不是首页第一主线。

周期交互硬约束：**每个图表都要支持季度 / 年度数据切换，默认展示年度数据**。年度用于默认呈现长期经营主线；季度用于下钻最新变化、短期异常、CAC 抬升、take rate 变化和监管冲击。若某指标在某周期没有披露，必须标注缺失，不得估算冒充。

---

## 1. 当前公司最好的地方

### 1.1 客户基础仍在高质量扩张

管理层在业绩公告和业绩会里几乎总是先讲 `funded accounts`。这说明公司把有资产客户视为最重要的经营先行指标。

近期表述重点：

- 2025 全年新增超过 95 万个净新 funded accounts，高于全年指引。
- 2026Q1 新增 22.5 万个净新 funded accounts。
- 2026Q2 新增 25.2 万个净新 funded accounts，总 funded accounts 达约 384 万。
- 2026 全年仍维持 80 万净新增 funded accounts 指引。

这说明：

```text
增长不是单季脉冲，而是跨市场、多季度持续发生。
```

看板应突出：

```text
Funded Accounts
Net New Funded Accounts
Guidance Completion
Net New by Region, if available
```

---

### 1.2 客户资产 AUM 已成为核心护城河

管理层第二个高频指标是 `client assets`，而且会解释增长来源：

```text
client assets 增长 = 市值变化 + 净入金
```

2026Q2 表述中，客户资产达约 1.4 万亿港元，同比增长 43.6%，环比增长 14.5%。管理层特别说明：主要由客户持仓市值上升驱动，其次为净入金贡献。

这背后的经营含义：

```text
AUM 是佣金、利息、融资融券、财富管理、客户留存的共同底座。
```

所以 v2 看板要把 AUM 放在首页，而不是藏在增长模块里。

必须展示：

```text
Client Assets
Daily Average Client Assets
Client Assets per Funded Account
Net Asset Inflow, if available
Market-to-market impact, if disclosed
```

---

### 1.3 交易量与融资融券余额是收入弹性的直接来源

管理层在 CEO 段落中会紧接着讲：

- total trading volume
- U.S. stock trading volume
- Hong Kong stock trading volume
- margin financing and securities lending balance

2026Q2 中，总交易额约 6.42 万亿港元，创历史新高；融资融券及证券借贷余额达 951 亿港元。

这说明富途收入弹性来自两类活跃：

```text
交易活跃 → 佣金收入
融资/证券借贷活跃 → 利息收入
```

看板首页要展示：

```text
Trading Volume
Trading Volume by Market: U.S. / Hong Kong
Margin Financing & Securities Lending Balance
```

这比单看 revenue 更接近老板经营动作。

---

### 1.4 全球化进入兑现阶段，不只是故事

管理层反复讲各市场：

- 香港：成熟市场，仍能拿高价值客户。
- 新加坡：已经盈利，经营杠杆继续释放。
- 马来西亚：连续多个季度领跑新增客户，并在 2026Q2 达到经营利润 break-even。
- 美国：活跃交易者、新产品、prediction market 驱动促活与拉新。
- 日本 / 澳洲 / 加拿大：客户资产与客户质量提升。
- 泰国：东南亚自然延伸，牌照是未来锚点。

这不是单纯“海外扩张”，而是：

```text
不同市场处于不同成熟阶段：
获客期 → 资产积累期 → break-even → 经营杠杆释放期
```

看板应做“市场成熟度矩阵”：

| 市场 | 当前角色 | 看板指标 |
|---|---|---|
| 香港 | 成熟基本盘 | 净新增、AUM、留存、高价值客户 |
| 新加坡 | 盈利样板 | AUM/PC、利润率、经营杠杆 |
| 马来西亚 | 高增长转盈亏平衡 | 净新增、CAC、break-even 状态 |
| 美国 | 活跃交易 / 新品类 | trading volume、prediction market、ARPU |
| 日本/澳洲/加拿大 | 培育增长 | AUM/PC、客户质量 |
| 泰国 | 新牌照 / 未来增长 | launch readiness |

---

### 1.5 收入结构更均衡，抗周期能力增强

CFO 的收入拆解固定为：

```text
Revenue
= Brokerage commission and handling charge income
+ Interest income
+ Other income
```

富途当前的好处是：

- 佣金收入受交易量驱动；
- 利息收入受融资融券、银行存款、证券借贷驱动；
- 其他收入受 FX、IPO financing、fund distribution 等驱动；
- 财富管理和企业服务正在增加非交易收入来源。

这使富途从“单纯交易佣金 beta”变成更均衡的平台型金融服务公司。

看板要显示：

```text
Revenue Mix
Commission Revenue
Interest Income
Other Income
Wealth Management Client Assets
IPO/IR Clients
```

---

### 1.6 经营杠杆仍强

CFO 每次讲完成本和费用后，都会落到：

```text
Operating income
Operating margin
Net income
Net margin
```

重点不是利润绝对值，而是：

```text
收入增长是否能转化为更高利润率？
```

2025Q4/全年和 2026Q2 都显示经营杠杆较强。尤其是 2025 全年，收入大幅增长，利润率也明显提升。

看板要把经营杠杆放到老板视角首页：

```text
Operating Margin
Net Margin
Revenue YoY vs Opex YoY
Incremental Operating Margin
```

---

## 2. 当前核心问题：看板必须盯什么

### 2.1 CAC 抬升：当前最重要的经营效率问题

2026Q2 Q&A 中，分析师直接追问 CAC。管理层回答：

- Q2 blended CAC 约 HK$2,600；
- 仍在全年 HK$2,500–3,000 指引区间；
- Q2 CAC 环比上升主要因为监管事件导致净新增 funded accounts 偏低；
- 同时公司仍维持品牌建设投入，以支持长期增长和更高客户终身价值；
- 7 月 CAC 环比继续上升。

这说明 CAC 已经不是二级成本项，而是老板必须总览监控的指标。

看板要回答：

```text
CAC 上升是坏事吗？
```

需要拆成三层：

```text
1. 分子：Selling & Marketing Expense 是否上升？为什么？品牌投放还是获客投放？
2. 分母：Net New Funded Accounts 是否受监管/市场扰动压低？
3. 质量：AUM/PC、ARPU、留存率是否支撑更高 CAC？
```

核心图表：

```text
CAC vs Guidance Range
CAC vs Net New Funded Accounts
CAC vs ARPU / Annualized ARPU
CAC vs Client Assets per Funded Account
```

---

### 2.2 ARPU 与 AUM/PC：增长质量不能只看客户数

管理层在 Q&A 中重点讲“新客收入贡献”“客户质量结构性上移”“average client assets rose”。这说明公司并不只看新增 funded accounts，而是看新增客户质量。

因此看板要避免一个误区：

```text
只看 PC 增长 = 容易误判低质量扩张
```

必须并排看：

```text
Funded Accounts
Client Assets per Funded Account
Revenue per Funded Account / ARPU
New Funded Account Revenue Quality, if disclosed
Retention Rate, if disclosed
```

如果新客收入不可得，就要明确标注不可得，不要估算。

---

### 2.3 blended commission rate 下滑：要拆交易量增长和 take rate

2026Q2 中，CFO 解释佣金率下滑不是因为调价，而是客户交易行为变化：

- 衍生品占比略降；
- 更多客户交易高价美股和大额期权合约；
- 没有 fee menu price change。

这说明看板不能只看 commission revenue，需要拆成：

```text
Commission Revenue
= Trading Volume × Blended Commission Rate
```

核心问题：

```text
交易量增长能否抵消 take rate 下滑？
```

看板应新增：

```text
Trading Volume
Commission Revenue
Implied Commission Take Rate = Commission Revenue / Trading Volume
Market Mix: U.S. vs HK
Product Mix: stock vs options, if available
```

---

### 2.4 利息收入占比高：利率周期风险必须显性化

利息收入当前很强，来自：

- margin financing
- bank deposits
- securities lending

但这也意味着：

```text
降息周期 / 融资需求变化 / 证券借贷余额下降都会影响收入韧性。
```

看板要把利息收入拆开，而不是只放一个 interest income：

```text
Interest Income
Interest Expense
Net Interest Spread proxy
Margin Financing & Securities Lending Balance
Interest Income / Client Assets
```

---

### 2.5 中国大陆监管影响：必须区分一次性与持续性

2026Q1 财报中，监管罚没已经影响净利润；2026Q2 Q&A 中，管理层又谈到新规后的客户资产流出、留存率和海外增长。

看板要区分：

```text
一次性财务冲击：罚没 / GAAP adjustment
持续性经营冲击：客户流失、资产流出、收入贡献变化、合规成本
```

建议总览增加“特殊事项调整”：

```text
Reported Net Income
Adjusted Operating Net Income proxy
One-off Items
Client Outflow / Retention impact, if disclosed
```

---

### 2.6 海外市场处于不同成熟阶段，不能一刀切看 CAC

马来西亚、新加坡、美国、日本等市场处于不同阶段。CAC 上升并不一定代表坏，如果对应的是：

- 新市场品牌建设；
- 高价值客户获取；
- AUM/PC 提升；
- 市场接近 break-even；

则是可接受投入。

看板要做：

```text
Market Stage Matrix
```

核心不是地区收入估算，而是：

```text
新增贡献
客户质量
AUM/PC
是否 break-even
是否释放 operating leverage
```

---

## 3. v2 老板视角总分总结构

### 3.1 总：经营健康度总览

首页不要先讲收入公式，先回答：

```text
本季经营是否健康？
```

建议首页模块：

```text
经营状态标签：
高质量增长 / 投入前置 / 周期驱动 / 监管扰动 / 获客效率承压

核心 KPI：
1. Funded Accounts
2. Net New Funded Accounts
3. Client Assets
4. Trading Volume
5. Margin Financing & Securities Lending Balance
6. Revenue
7. CAC
8. Operating Margin / Net Margin
```

### 3.2 分：增长飞轮

```text
Funded Accounts
→ Client Assets
→ Trading Volume / Margin Balance
→ Revenue Mix
```

要回答：

```text
客户有没有增长？
资产有没有沉淀？
客户有没有交易和加杠杆？
收入结构是否更健康？
```

### 3.3 分：收入质量

这里再放收入公式：

```text
Revenue = PC × ARPU
```

但要升级：

```text
Revenue per Funded Account
= Commission ARPU + Interest ARPU + Other ARPU

Commission Revenue = Trading Volume × Take Rate
Interest Income = Margin Balance / Interest-bearing Assets × Spread proxy
Other Income = Wealth / IPO / FX / Other service income
```

### 3.4 分：成本纪律

```text
Cost Discipline
= CAC + Expense Ratio + Operating Leverage
```

按 CFO 口径拆：

```text
Total costs
├── Brokerage commission and handling charge expenses
├── Interest expenses
└── Processing and servicing costs

Operating expenses
├── R&D
├── Selling and marketing
└── G&A
```

### 3.5 总：最新经营判断

自动生成或手写模板：

```text
本季公司好的地方：
1. funded accounts 继续增长，说明增长飞轮仍在。
2. client assets 增长，说明资产沉淀和客户质量仍在改善。
3. trading volume / margin balance 强，说明客户活跃和收入弹性强。
4. revenue mix 多元，佣金、利息、其他收入共同贡献。
5. operating margin / net margin 维持高位，经营杠杆仍强。

本季核心问题：
1. CAC 是否继续上升，是否仍在指引区间？
2. ARPU / AUM per funded account 是否支撑更高获客投入？
3. take rate 下滑是否被交易量增长抵消？
4. 利息收入是否面临利率周期风险？
5. 监管冲击是否从一次性财务影响演变为客户/资产/收入持续影响？
```

---

## 4. v2 投资人视角调整

投资人视角可以保留，但要从老板视角派生：

```text
投资人视角 = 经营飞轮质量 + 盈利质量 + 估值 + 股东回报 + 风险
```

核心模块：

```text
1. Growth Quality
 - Funded accounts
 - Client assets
 - Revenue growth
 - ARPU / AUM per account

2. Profit Quality
 - Gross margin
 - Operating margin
 - Net margin
 - Non-GAAP adjusted net income

3. Balance Sheet / Cash / Capital Return
 - Cash / equity
 - buyback
 - dividends if any

4. Valuation
 - PE / PS / PB
 - market cap vs earnings power

5. Risk
 - CAC
 - take rate
 - interest rate cycle
 - regulatory impact
 - overseas execution
```

---

## 5. 最终看板优先级

### P0：首页必须出现

```text
Funded Accounts
Net New Funded Accounts
Client Assets
Trading Volume
Margin Financing & Securities Lending Balance
Revenue
CAC
Operating Margin / Net Margin
```

### P1：收入质量

```text
Revenue = Funded Accounts × ARPU
Commission / Interest / Other ARPU
Trading Volume × Take Rate
Interest Income vs Margin Balance
Other Income vs Wealth / IPO / FX
```

### P2：成本纪律

```text
CAC vs Guidance
S&M vs Net New Funded Accounts
Cost waterfall
Opex waterfall
Revenue growth vs Opex growth
Incremental operating margin
```

### P3：战略进展

```text
Market maturity matrix
Wealth management assets
IPO/IR clients
Crypto / Prediction market / AI
Regulatory one-off and ongoing impact
```

---

## 6. 对原方案的具体改动

| 原方案 | v2 调整 |
|---|---|
| 老板视角按收入/成本二分 | 改为经营飞轮 + 经营纪律，总分总 |
| `Revenue = PC × ARPU` 放首页 | 下沉到收入质量拆解 |
| PC | 改为 Funded Accounts（PC） |
| ARPU 单独看 | 与 AUM/PC、新客质量、留存一起看 |
| CAC 在成本页 | CAC 上移到首页 |
| 成本泛泛拆 | 按 CFO waterfall 拆 Total Costs / Opex |
| 全球化作为叙事 | 改为各市场成熟度和盈利阶段 |
| 新业务作为亮点 | 改为拉新、促活、交叉销售、未来 monetization 能力 |

---

## 7. 下一步建议

1. 先基于本文件更新 `dashboard-structure-v2.md`。
2. 再做 `data/schema.json`，把首页 P0 指标全部结构化。
3. 最后实现 `app/` 静态看板。

优先做老板视角，因为老板视角结构明确后，投资人视角可以复用其底层指标。
