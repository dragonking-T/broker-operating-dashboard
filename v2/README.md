# 经营看板 v2（多公司 · API 优先）

> **2026-08 重构**：修复 GPT 版数据错乱（PDF 多列利润表取错列，成本/经营利润偏差 60–82%），
> 改为 **Futu OpenAPI 优先 + 财报PDF兜底 + 双校验** 的可扩展多公司架构。
> 诊断与方案见 `docs/REBUILD-PLAN.md`，数据管线见 `build/README.md`。

## 2026 Q3 发布

- 经营终端使用墨蓝配色与香槟金报告期标记。首屏将营业收入、期末账户数和 ARPU 并列展示，趋势图和财报表随报告期切换。
- 五家券商季度数据截至 2026 Q3，最新完整财年为 2025。年度趋势含 2026 Q1–Q3 实际累计参考点。
- 选择「季度 → 报告期」可查看 2026 Q2。财报快照、总览、ROCA／EOCA 和增长飞轮随所选报告期更新，同业对比沿用所选季度。

[打开看板](index.html?ticker=US.FUTU&quarter=2026Q2) · [数据核对记录](data/quality/2026Q3.json)

页面随站点提供 Instrument Sans 和 IBM Plex Mono，两种字体均采用 SIL Open Font License 1.1。 [Instrument Sans 许可](vendor/fonts/instrument-sans.woff2.license.txt) · [IBM Plex Mono 许可](vendor/fonts/ibm-plex-mono.woff2.license.txt)

## 历史数据构建

```bash
python3 build/fetch_openapi.py    # 拉 OpenAPI（需 OpenD 在 127.0.0.1:11111）
python3 build/extract_futu_pdf.py # 富途运营指标（PDF）
python3 build/build.py            # 生成 data/companies/*.json + data/dashboard_db.js
open index.html                   # 看板；顶部可切换：富途/老虎/盈透/Robinhood/嘉信
```

## 收录公司

| 公司 | Ticker | 数据 |
|------|--------|------|
| 富途控股 | US.FUTU | OpenAPI 全量 + 财报PDF运营指标（双校验，主看板）|
| 老虎证券 | US.TIGR | OpenAPI |
| 盈透证券 | US.IBKR | OpenAPI |
| Robinhood | US.HOOD | OpenAPI |
| 嘉信理财 | US.SCHW | OpenAPI（银行族）|

- 通用财务来自 OpenAPI（权威）；券商运营指标 OpenAPI 不含，仅富途从财报PDF提取并交叉校验。
- 每次构建产出 `data/quality/<TICKER>.report.json`；校验不过的字段留空不编造。
- 旧数据文件 `data/*.deprecated` 保留作历史参考，看板已不加载。

## 目录结构

```text
v2/
├── README.md
├── docs/
│   ├── management-thinking-and-dashboard-v2.md        # 当前最新版分析：管理层经营思维 + 看板结构优化
│   ├── dashboard-structure-v2.md                      # 看板信息架构与模块设计
│   ├── futu-dashboard-v2-plan.original.md             # 早期方案备份
│   └── management-thinking-and-dashboard-implications.original.md
├── source-docs/
│   ├── financial-results/                             # 用户手动下载的 2019Q1–2026Q2 财报 PDF，共 30 份
│   ├── futunn-posts/                                  # 富途牛牛社区业绩会帖子 raw HTML / markdown 抽取文本
│   ├── manifests/                                     # 文件清单与抓取 manifest
│   └── scripts/                                       # 抓取脚本
├── data/                                              # 后续结构化数据输出
└── app/                                               # 后续看板前端实现
```

## 当前核心结论

周期交互硬约束：**每个图表都要支持季度 / 年度数据切换，默认展示年度数据**；季度用于下钻最新变化，年度用于默认呈现长期经营主线。

新版老板视角不应先从“收入 / 成本”两个财务科目展开，而应按管理层真实叙事改为：

```text
经营飞轮：Funded Accounts → Client Assets → Trading Volume / Margin Balance → Revenue Mix
经营纪律：CAC → Expense Ratio → Operating Leverage → Net Margin
```

`Revenue = PC × ARPU` 在经营总览首屏拆解营收，收入质量模块继续查看各项收入的构成。

## 当前最值得突出的好事

1. 客户基础继续扩张，funded accounts 仍是第一先行指标。
2. 客户资产 AUM 已过万亿港元级别，是利息收入、财富管理和融资融券的底层资产池。
3. 交易量与融资融券余额创高/高增，说明客户活跃度和杠杆使用强。
4. 海外市场，尤其马来西亚、新加坡、美国，正在贡献新增客户和资产质量提升。
5. 收入结构更均衡：佣金、利息、其他收入共同驱动。
6. 经营杠杆强，收入增长能持续转化为 operating margin / net margin。

## 当前核心问题

1. CAC 抬升，需要判断是短期监管扰动 / 品牌投入前置，还是获客效率恶化。
2. ARPU / AUM per funded account 要持续验证新客质量，避免只看客户数增长。
3. blended commission rate 受交易结构影响下滑，需要拆交易量增长与 take rate 下滑。
4. 利息收入占比较高，后续利率周期变化会影响收入韧性。
5. 中国大陆监管影响需要和经营性盈利分开看，同时观察资产流出、客户留存和收入贡献变化。
6. 海外市场处于不同成熟阶段，要区分“增长期投入”和“盈利期经营杠杆”。
