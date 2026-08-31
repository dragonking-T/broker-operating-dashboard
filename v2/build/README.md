# 数据构建管线 (build/)

看板数据全部由本目录脚本从 **Futu OpenAPI** + **本地财报PDF** 生成，看板本身只读静态产物。
修复了 GPT 版"PDF 多列利润表取错列（季度当成年度）"导致的成本/经营利润 60–82% 误差。

## 数据源优先级

1. **P0 Futu OpenAPI**（权威）：利润表 / 资产负债表 / 现金流 / 主营构成（业务维度） / 估值(PE/PB/PS) / 经营效率。
   富途及同业(TIGR/IBKR/HOOD/SCHW)全走 OpenAPI，历史拉到接口最早年份。
2. **P3 本地财报PDF**（仅富途，兜底）：OpenAPI 不含的券商运营指标——
   Funded Accounts / Client Assets(AUM) / Trading Volume / Margin Balance / Net New。
   只解析财报顶部 "Operational Highlights" 区，天然区分季度/年度，避免 GPT 的错列问题。

## 前置条件

- OpenD 运行在 `127.0.0.1:11111`（可用 `FUTU_OPEND_HOST/PORT` 覆盖），`futu-api` 已安装。
- 富途财报文本在 `../source-docs/financial-results-text/*.txt`。

## 运行

```bash
# 1) 拉 OpenAPI（全部公司；约 3–5 分钟，受 30次/30秒 限速）
python3 build/fetch_openapi.py               # 或指定：python3 build/fetch_openapi.py US.FUTU

# 2) 提取富途运营指标（PDF）
python3 build/extract_futu_pdf.py

# 3) 规范化 + 校验 + 生成看板数据
python3 build/build.py
```

产物：
- `data/companies/<TICKER>.json`：每公司通用 schema（annual/quarterly/valuation/efficiency）。
- `data/companies/index.json`：公司列表（切换器用）。
- `data/quality/<TICKER>.report.json`：**数据质量报告**——勾稽问题、置信度计数。
- `data/dashboard_db.js`：看板实际加载的 JS bundle（`window.DASHBOARD_DB`，file:// 可用）。
- `data/raw/*.json`：OpenAPI/PDF 原始缓存（可追溯，不进看板）。

## 加新公司

只改 `build/companies.json` 加一条，然后重跑三步。字段：
- `ticker`（如 `US.XXXX`）、`display`、`industry`（`broker` / `broker_bank` / 其他）、
  `report_currency`、`pdf_operational`（是否有本地财报PDF可提运营指标，通常 false）。
- 不同行业：`industry` 决定看板显示哪些专属模块；无运营指标时飞轮模块自动隐藏并提示。

## 准确性保证

- **跨源校验**：PDF 运营记录与 OpenAPI 同期收入对齐；利润表内部勾稽（毛利=收入−成本、净利率合理性）。
- **置信度标签**：`verified`(OpenAPI 或跨源一致) / `single_source`(仅PDF) / `conflict`(冲突，报告里列出)。
- **不编数**：校验不过的字段留空显示"—"或"待披露"。
- 富途年度收入/成本/经营利润/净利/佣金/利息 已与 30 份财报 PDF 原文核对，**0 误差**（见 build 输出"勾稽问题 0"）。

## 已知的良性校验告警

- TIGR 2016 / HOOD 2021（IPO 年，巨额股权激励）净利率 < −150%，是**真实数据**，校验器按设计标出以便复核，非错误。
- 同业券商运营指标(AUM/账户数)口径各家不同且无本地PDF，未接入——这是刻意留空，不是缺陷。
