# v2 通用数据架构：API 优先、多股票可切换

## 0. 结论

后续看板不要再以 `FUTU` 的静态 JSON 为中心，而要改成通用证券数据层：

```text
Security Master
→ Data Source Registry
→ Raw Source Tables
→ Normalized Fact Tables
→ Derived Metrics
→ Dashboard View Models
```

数据源优先级：

```text
P0 富途 OpenAPI / F10
P1 免费、可校验的公开结构化数据源
P2 公司 IR / SEC / 交易所官方披露
P3 本地 PDF 抽取兜底
```

原则：

1. **API 优先**：凡是富途 OpenAPI 能拿到的，优先用 OpenAPI。
2. **来源可追溯**：每个指标保留 `source_id / source_url / source_file / confidence / extracted_at`。
3. **通用 schema**：不要为 FUTU 写死字段，后续可切换 AAPL、TSLA、腾讯等。
4. **公司特有经营指标单独建表**：如 FUTU 的 funded accounts、client assets、trading volume、CAC，不强行塞进通用三大表。
5. **不要编数据**：没有可信来源就显示缺失或待接入。

---

## 1. 数据源优先级

### P0：富途 OpenAPI / F10

适合字段：

| 数据类型 | 接口 | 说明 |
|---|---|---|
| 利润表 | `get_financials_statements.py --statement-type 1` | revenue、cost、gross profit、opex、net income 等 |
| 资产负债表 | `--statement-type 2` | cash、assets、liabilities、equity |
| 现金流量表 | `--statement-type 3` | operating cash flow、capex、financing cash flow |
| 关键指标 | `--statement-type 4` | EPS、ROE、ROA、margin 等，视接口返回 |
| 主营构成 | `get_financials_revenue_breakdown.py` | 产品/业务/地区收入结构，视公司披露 |
| 估值 | `get_valuation_detail.py` | PE/PB/PS、历史估值、分位 |
| 回购 | `get_corporate_actions_buybacks.py` | 回购记录，若市场支持 |
| 分红 | `get_corporate_actions_dividends.py` | 股息/派息 |
| 股东 | `get_shareholders_*` | 机构持股、持股变化 |
| 经营效率 | `get_company_operational_efficiency.py` | 员工数、人均营收/利润 |
| 快照 | `get_snapshot.py` | 最新市值、PE、PB、PS、价格 |

### P1：免费公开结构化数据源

用于补 OpenAPI 缺口：

| 数据 | 免费源候选 | 注意 |
|---|---|---|
| SEC filings | SEC EDGAR submissions / companyfacts | 适合美股财报、XBRL、20-F、6-K |
| 美股价格/市值 | Stooq、Nasdaq公开页、Yahoo query chart（非官方） | 需标注可靠性，避免商用限制 |
| 宏观利率 | FRED / Fed | 利率周期分析 |
| 汇率 | ECB / exchangerate.host 等 | 统一币种换算 |

### P2：公司 IR / SEC / 交易所官方披露

用于公司特有经营指标：

- FUTU funded accounts
- client assets / AUM
- trading volume
- margin financing balance
- CAC guidance
- geographic commentary
- one-off regulatory items

### P3：本地 PDF 抽取兜底

仅当 P0/P1/P2 不可用或字段质量不足时使用。

要求：

```text
raw_pdf → pdftotext/raw_text → regex/table extractor → normalized table → manual QA flag
```

每个 PDF 抽取字段必须写入 source manifest。

---

## 2. 通用数据库表结构

建议先用 SQLite / DuckDB / JSONL 都可，逻辑 schema 如下。

### 2.1 security_master

```sql
CREATE TABLE security_master (
 security_id TEXT PRIMARY KEY, -- e.g. US.FUTU
 ticker TEXT,
 market TEXT,
 name TEXT,
 currency TEXT,
 isin TEXT,
 cik TEXT,
 status TEXT,
 created_at TEXT,
 updated_at TEXT
);
```

### 2.2 source_registry

```sql
CREATE TABLE source_registry (
 source_id TEXT PRIMARY KEY,
 security_id TEXT,
 source_type TEXT, -- futu_api / sec_edgar / ir_pdf / futunn_post / manual
 source_name TEXT,
 source_url TEXT,
 source_file TEXT,
 fetched_at TEXT,
 parser_version TEXT,
 confidence TEXT,
 notes TEXT
);
```

### 2.3 financial_statement_fact

通用三大表。

```sql
CREATE TABLE financial_statement_fact (
 security_id TEXT,
 period TEXT, -- 2025 / 2026Q2
 period_type TEXT, -- annual / quarter / ttm
 statement_type TEXT, -- income / balance / cashflow / key_metrics
 metric TEXT,
 value REAL,
 currency TEXT,
 unit TEXT,
 source_id TEXT,
 confidence TEXT,
 PRIMARY KEY (security_id, period, period_type, statement_type, metric, source_id)
);
```

示例 metric：

```text
revenue
commission_revenue
interest_income
other_income
total_costs
rd_expense
selling_marketing_expense
ga_expense
operating_income
net_income
cash
total_assets
total_liabilities
shareholders_equity
operating_cash_flow
capex
free_cash_flow
```

### 2.4 operating_metric_fact

公司特有经营指标。

```sql
CREATE TABLE operating_metric_fact (
 security_id TEXT,
 period TEXT,
 period_type TEXT,
 metric TEXT,
 value REAL,
 unit TEXT,
 source_id TEXT,
 confidence TEXT,
 notes TEXT,
 PRIMARY KEY (security_id, period, period_type, metric, source_id)
);
```

FUTU 指标：

```text
funded_accounts
net_new_funded_accounts
brokerage_accounts
users
client_assets
daily_average_client_assets
net_new_aum_proxy
trading_volume_total
trading_volume_us
trading_volume_hk
margin_financing_balance
wealth_management_assets
ipo_ir_clients
retention_rate
```

### 2.5 revenue_breakdown_fact

```sql
CREATE TABLE revenue_breakdown_fact (
 security_id TEXT,
 period TEXT,
 period_type TEXT,
 dimension TEXT, -- business / product / geography
 item TEXT,
 value REAL,
 currency TEXT,
 pct REAL,
 source_id TEXT,
 confidence TEXT,
 PRIMARY KEY (security_id, period, period_type, dimension, item, source_id)
);
```

FUTU 示例：

```text
business: commission / interest / other
business: wealth_management / ipo_ir / fx if disclosed
```

### 2.6 corporate_action_fact

```sql
CREATE TABLE corporate_action_fact (
 security_id TEXT,
 action_type TEXT, -- buyback / dividend / split
 action_date TEXT,
 amount REAL,
 currency TEXT,
 shares REAL,
 price REAL,
 source_id TEXT,
 notes TEXT
);
```

### 2.7 market_data_fact

```sql
CREATE TABLE market_data_fact (
 security_id TEXT,
 date TEXT,
 metric TEXT, -- close / market_cap / pe / pb / ps / volume
 value REAL,
 currency TEXT,
 source_id TEXT,
 PRIMARY KEY (security_id, date, metric, source_id)
);
```

### 2.8 derived_metric_fact

所有派生指标单独存，避免和原始数据混淆。

```sql
CREATE TABLE derived_metric_fact (
 security_id TEXT,
 period TEXT,
 period_type TEXT,
 metric TEXT,
 value REAL,
 unit TEXT,
 formula TEXT,
 input_metrics TEXT, -- JSON
 source_ids TEXT, -- JSON
 confidence TEXT,
 PRIMARY KEY (security_id, period, period_type, metric)
);
```

示例：

```text
arpu = revenue / funded_accounts
cac = selling_marketing_expense / net_new_funded_accounts
aum_per_funded_account = client_assets / funded_accounts
implied_take_rate_bps = commission_revenue / trading_volume_total * 10000
operating_margin = operating_income / revenue
net_margin = net_income / revenue
cost_share_rd = rd_expense / total_cost_and_opex
```

---

## 3. 数据接入流程

```text
1. ingest_futu_api.py
 - 拉 F10 财务、主营构成、估值、回购、分红、股东、经营效率

2. ingest_public_sources.py
 - SEC EDGAR / FRED / 其他免费结构化源

3. ingest_ir_pdf.py
 - 仅补 API 没有的运营指标和管理层口径

4. normalize.py
 - 把各来源映射到 fact tables

5. derive_metrics.py
 - 统一计算 ARPU / CAC / take rate / margin 等

6. build_dashboard_data.py
 - 生成前端可直接消费的 JSON/JS
```

---

## 4. 数据质量规则

### confidence 分级

| 级别 | 含义 |
|---|---|
| A | OpenAPI 与官方 PDF/SEC 一致 |
| B | 单一官方结构化来源 |
| C | 官方 PDF 抽取，已人工/规则校验 |
| D | 免费第三方公开源，需要复核 |
| X | 缺失或不可用，不展示数值 |

### 冲突处理

```text
OpenAPI 与 PDF 不一致：保留两条 source，dashboard 默认优先 OpenAPI，但标注 discrepancy。
年度/季度口径不一致：不能强行换算，必须标注 period_type。
资产负债表时点指标：年度取年末值，季度取季末值。
收入/费用流量指标：年度取全年值，季度取单季值。
```

---

## 5. 多股票切换设计

前端不要写死 FUTU：

```js
state = {
 securityId: 'US.FUTU',
 view: 'boss' | 'investor',
 periodType: 'annual' | 'quarterly'
}
```

Dashboard 数据格式：

```json
{
 "securities": [{"security_id":"US.FUTU","name":"Futu Holdings"}],
 "data": {
 "US.FUTU": {
 "annual": [],
 "quarterly": [],
 "metadata": {}
 }
 }
}
```

未来增加股票：

```bash
python ingest_futu_api.py --code US.AAPL
python build_dashboard_data.py --code US.AAPL
```

---

## 6. FUTU 特殊字段处理

FUTU 的老板视角需要额外运营字段：

```text
funded_accounts
client_assets
trading_volume_total
margin_financing_balance
wealth_management_assets
ipo_ir_clients
cac_guidance
```

这些不是所有公司都有，所以放 `operating_metric_fact`，并在前端按公司能力启用/隐藏模块。

---

## 7. 下一步建议

1. 把当前 `futu_financial_db.json` 迁移为 SQLite/DuckDB。
2. 先实现 `ingest_futu_api.py`，OpenAPI 能拿的全部改成 API 主源。
3. PDF 抽取只保留运营指标和 API 缺口字段。
4. 前端改成 `security_id` 驱动，支持股票切换。
