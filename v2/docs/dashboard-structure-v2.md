# 富途控股经营看板 v2 信息架构

## 1. 设计原则

### 1.1 总分总

```text
总：经营健康度总览
分：增长飞轮 / 收入质量 / 成本纪律 / 战略进展
总：最新经营结论与核心问题
```

### 1.2 周期切换硬约束

所有图表都必须支持：

```text
periodType = annual | quarterly
默认 periodType = annual
```

设计含义：

- **默认年度**：先看长期经营主线、战略兑现、经营杠杆。
- **切换季度**：下钻最新拐点、短期异常、监管冲击、CAC 抬升、take rate 变化。
- 每个图表的数据 schema 都要同时预留 annual 与 quarterly 两个入口；若某指标只有年度或季度数据，界面必须明确标注“该周期暂无披露”，不能用估算冒充。

### 1.3 先老板，后投资人

老板视角关注：

```text
经营动作是否有效？
资源投入是否划算？
增长质量是否改善？
风险是否在可控范围内？
```

投资人视角关注：

```text
增长是否可持续？
利润是否高质量？
估值是否合理？
风险是否被定价？
```

---

## 2. 老板视角结构

### 2.1 总：经营健康度总览

首屏回答：

```text
本季经营是高质量增长、投入前置、周期驱动，还是监管扰动？
```

核心 KPI：

| 优先级 | 指标 | 说明 |
|---|---|---|
| P0 | Funded Accounts | 管理层第一先行指标 |
| P0 | Net New Funded Accounts | 获客动能 |
| P0 | Client Assets | 资产沉淀与护城河 |
| P0 | Trading Volume | 佣金收入弹性 |
| P0 | Margin Financing & Securities Lending Balance | 利息收入弹性 |
| P0 | Revenue | 经营结果 |
| P0 | CAC | 获客效率与成本纪律 |
| P0 | Operating Margin / Net Margin | 经营杠杆结果 |

首页图表：

```text
1. 经营飞轮指标趋势：Funded Accounts / Client Assets / Trading Volume
2. CAC vs guidance range
3. Revenue mix
4. Operating margin / net margin
```

---

### 2.2 分一：增长飞轮

```text
Funded Accounts
→ Client Assets
→ Trading Volume / Margin Balance
→ Revenue Mix
```

#### 模块 A：客户增长

指标：

```text
Funded Accounts
Net New Funded Accounts
Brokerage Accounts
Registered Users
Guidance Completion
```

图表：

```text
- funded accounts 趋势
- net new funded accounts 柱状图
- 2026 指引完成度
```

#### 模块 B：资产沉淀

指标：

```text
Client Assets
Daily Average Client Assets
Client Assets per Funded Account
Net Asset Inflow, if available
```

图表：

```text
- client assets 趋势
- client assets per funded account
- AUM YoY / QoQ
```

#### 模块 C：客户活跃

指标：

```text
Total Trading Volume
U.S. Stock Trading Volume
Hong Kong Stock Trading Volume
Margin Financing & Securities Lending Balance
```

图表：

```text
- trading volume by market
- margin balance trend
```

---

### 2.3 分二：收入质量

核心公式：

```text
Revenue = Funded Accounts × ARPU
```

但展示时要再拆一层：

```text
Revenue
= Commission Revenue
+ Interest Income
+ Other Income
```

#### 模块 A：PC × ARPU

指标：

```text
Revenue per Funded Account / ARPU
Commission ARPU
Interest ARPU
Other ARPU
Client Assets per Funded Account
```

图表：

```text
- Revenue vs Funded Accounts vs ARPU
- ARPU stack：commission / interest / other
```

#### 模块 B：佣金收入

公式：

```text
Commission Revenue = Trading Volume × Implied Take Rate
```

指标：

```text
Brokerage Commission Income
Trading Volume
Implied Commission Take Rate
Market Mix: U.S. / HK
```

#### 模块 C：利息收入

公式：

```text
Interest Income ≈ Margin Balance / Interest-bearing Assets × Spread proxy
```

指标：

```text
Interest Income
Interest Expense
Net Interest Income
Margin Financing & Securities Lending Balance
Interest Income / Client Assets
```

#### 模块 D：其他收入

指标：

```text
Other Income
Wealth Management Client Assets
IPO / IR Clients
FX / IPO financing / fund distribution service income, if available
```

---

### 2.4 分三：成本纪律

核心公式：

```text
Cost Discipline = CAC + Expense Ratio + Operating Leverage
```

#### 模块 A：CAC

公式：

```text
CAC = Selling & Marketing Expense / Net New Funded Accounts
```

指标：

```text
CAC
CAC Guidance Range
CAC / Annualized ARPU
CAC / Client Assets per Funded Account
S&M Expense / Revenue
```

图表：

```text
- CAC vs guidance range
- Selling & marketing expense vs net new funded accounts
- CAC / annualized ARPU
```

#### 模块 B：Total costs waterfall

按照 CFO 口径：

```text
Total Costs
├── Brokerage commission and handling charge expenses
├── Interest expenses
└── Processing and servicing costs
```

#### 模块 C：Opex waterfall

```text
Operating Expenses
├── R&D
├── Selling and marketing
└── G&A
```

#### 模块 D：经营杠杆

指标：

```text
Revenue YoY
Total Costs YoY
Operating Expenses YoY
Operating Income YoY
Operating Margin
Net Margin
Incremental Operating Margin
```

---

### 2.5 分四：战略进展

#### 市场成熟度矩阵

| 市场 | 阶段 | 看板指标 |
|---|---|---|
| 香港 | 成熟基本盘 | 高价值客户、留存、AUM、IPO 活跃 |
| 新加坡 | 盈利样板 | AUM/PC、利润率、经营杠杆 |
| 马来西亚 | 高增长转盈亏平衡 | 净新增、CAC、break-even |
| 美国 | 活跃交易 / 新品类 | trading volume、prediction market、ARPU |
| 日本/澳洲/加拿大 | 培育增长 | AUM/PC、客户质量 |
| 泰国 | 新牌照 | launch readiness |

#### 新业务

```text
AI
Crypto / PantherTrade
Prediction Market
Wealth Management
IPO / IR Corporate Services
```

展示原则：不只写故事，要关联经营作用：

```text
拉新 / 促活 / 提升 AUM / 提升 ARPU / 交叉销售 / 降低服务成本
```

---

### 2.6 总：最新经营结论

固定输出：

```text
当前公司好的地方：
1. 客户增长是否强？
2. AUM 是否沉淀？
3. 交易和融资活跃是否强？
4. 收入结构是否多元？
5. 经营杠杆是否兑现？

当前核心问题：
1. CAC 是否抬升？原因是什么？
2. ARPU / AUM per funded account 是否支撑 CAC？
3. take rate 是否下滑？是否被交易量抵消？
4. 利息收入是否有利率周期风险？
5. 监管影响是否持续？
```

---

## 3. 投资人视角结构

### 3.1 总：投资摘要

KPI：

```text
TTM Revenue
TTM Net Income
Revenue YoY
Net Margin
Operating Margin
ROE / ROA, if available
PE / PB / PS
Buyback Amount
```

### 3.2 分：成长质量

```text
Funded Accounts
Client Assets
Revenue
ARPU
AUM per Funded Account
```

### 3.3 分：盈利质量

```text
Gross Margin
Operating Margin
Net Margin
Non-GAAP Adjusted Net Income
One-off Items
```

### 3.4 分：现金流与资产负债表

```text
Operating Cash Flow
Free Cash Flow
Cash
Total Assets
Total Liabilities
Shareholders' Equity
```

### 3.5 分：股东回报与估值

```text
Buyback Program
Buyback Executed
Dividend, if any
PE / PB / PS
Valuation Percentile
```

### 3.6 总：投资结论与风险

风险：

```text
CAC 上升
Take rate 下滑
利率周期
监管影响
海外扩张执行
市场交易量周期
```

---

## 4. 数据优先级

### P0 必须结构化

```text
period
period_type
funded_accounts
net_new_funded_accounts
client_assets
daily_average_client_assets
trading_volume_total
trading_volume_us
trading_volume_hk
margin_financing_balance
revenue_total
commission_revenue
interest_income
other_income
total_costs
r_and_d
selling_marketing
g_and_a
operating_income
net_income
non_gaap_adjusted_net_income
cac
operating_margin
net_margin
```

### P1 补充

```text
wealth_management_client_assets
ipo_ir_clients
registered_users
brokerage_accounts
retention_rate
net_asset_inflow
commission_take_rate
interest_income_per_client_asset
```

---

## 5. 页面落地顺序

1. 老板视角总览。
2. 增长飞轮。
3. CAC 和成本纪律。
4. 收入质量。
5. 投资人视角。
6. 战略进展与风险。
