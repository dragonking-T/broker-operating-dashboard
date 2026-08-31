#!/usr/bin/env python3
"""
编排层：读取 data/raw/*.json (OpenAPI) + data/raw/US.FUTU.operational.json (PDF)，
规范化成看板消费的通用 schema，跑校验，写：
  data/companies/<TICKER>.json
  data/companies/index.json
  data/quality/<TICKER>.report.json

金额规范化：
  - 报表原始单位是"元"（HKD 或 USD）。看板沿用富途口径"亿"(1e8)。
  - 统一把利润表金额转成 "亿(报告币)"；AUM/交易量/融资余额转成看板单位：
      client assets -> 十亿(报告币)   trading volume -> 万亿   margin -> 十亿
    （与旧看板 dashboard_data.js 的量纲一致，前端无需改换算）
  - funded accounts -> 万户
"""
import os, sys, json, glob
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
RAW = os.path.join(V2, "data", "raw")
OUT_DIR = os.path.join(V2, "data", "companies")
QUAL_DIR = os.path.join(V2, "data", "quality")
REGISTRY = os.path.join(HERE, "companies.json")

sys.path.insert(0, HERE)
import fieldmap as FM
import validate as VAL

E8 = 1e8  # 亿


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def yi(v):  # 元 -> 亿
    return None if v is None else round(v / E8, 4)


def get_item(rec, fid):
    it = rec["items"].get(str(fid)) or rec["items"].get(fid)
    return it["v"] if it else None


def norm_period(period_text):
    """'2025/FY'->('2025','annual'); '2025/Q4'->('25Q4','quarter')"""
    if period_text.endswith("/FY"):
        return period_text[:4], "annual"
    y, q = period_text.split("/")
    return f"{y[2:]}{q}", "quarter"  # 25Q4，与旧看板季度标签一致


def build_income_rows(raw, ticker):
    imap = FM.income_map(ticker)
    annual, quarterly = {}, {}
    for r in raw["statements"]["income"]["reports"]:
        ft = r["financial_type"]
        if ft not in (1, 2, 3, 4, 7):
            continue
        p, ptype = norm_period(r["period"])
        row = {"p": p, "_currency": r.get("currency_code")}
        for fid, key in imap.items():
            row[key] = get_item(r, fid)
        (annual if ptype == "annual" else quarterly)[p] = row
    return annual, quarterly


def merge_balance_cashflow(raw, ticker, annual, quarterly):
    for stmt, mp in (("balance", FM.balance_map(ticker)), ("cashflow", FM.cashflow_map(ticker))):
        for r in raw["statements"].get(stmt, {}).get("reports", []):
            ft = r["financial_type"]
            if ft not in (1, 2, 3, 4, 7):
                continue
            p, ptype = norm_period(r["period"])
            target = (annual if ptype == "annual" else quarterly).get(p)
            if not target:
                continue
            for fid, key in mp.items():
                v = get_item(r, fid)
                if v is not None:
                    target[key] = v


def _classify_biz(name):
    """把主营构成分类名归入 comm/int/oth。兼容各公司命名差异。
    佣金类: 佣金/手续费/commission/交易佣金；利息类: 利息/interest；其余归 oth。"""
    n = name.lower()
    if ("佣金" in name) or ("手续费" in name) or ("commission" in n):
        return "comm"
    if ("利息" in name) or ("interest" in n):
        return "int"
    return "oth"


def build_breakdown(raw):
    """业务维度收入构成 -> 每期 {period: {comm,int,oth 金额+占比}}。
    多家公司分类名不同（佣金/利息/Other revenues/融资服务费/Risk exposure fees...），
    统一归三桶；单一分部（如 HOOD 的'单一分部'）无法拆分则跳过（前端留空不编造）。"""
    out = {}
    for per in raw.get("revenue_breakdown", {}).get("periods", []):
        pt = per.get("period")
        if not pt:
            continue
        biz = [b for b in per["breakdown_list"] if b.get("type") == 8]
        if not biz:
            continue
        items = biz[0]["item_list"]
        names = [it["name"] for it in items]
        # 单一分部/无实质拆分 -> 跳过
        if len(items) <= 1 or any("单一分部" in nm or "single" in nm.lower() for nm in names):
            continue
        buckets = {"comm": 0.0, "int": 0.0, "oth": 0.0}
        rbuckets = {"comm": 0.0, "int": 0.0, "oth": 0.0}
        has_amt = False
        for it in items:
            cat = _classify_biz(it["name"])
            amt = it.get("main_oper_income")
            ratio = it.get("ratio")
            if amt is not None:
                buckets[cat] += amt; has_amt = True
            if ratio is not None:
                rbuckets[cat] += ratio
        m = {}
        for k in ("comm", "int", "oth"):
            m[k] = {"amt": buckets[k] if has_amt else None,
                    "ratio": round(rbuckets[k], 4) if rbuckets[k] else None}
        p, ptype = norm_period(pt)
        out[p] = {"type": ptype, "mix": m}
    return out


def to_dashboard_row(inc, bd_entry, op_entry, ticker):
    """把规范化利润表行 + 收入构成 + 运营指标 拼成看板行（单位换算 + 派生 + source 标签）。"""
    p = inc["p"]
    rev = yi(inc.get("revenue"))
    row = {
        "p": p,
        "revenue": rev,
        "cost": yi(inc.get("total_cost")),
        "gp": yi(inc.get("gross_profit")),
        "op": yi(inc.get("operating_income")),
        "net": yi(inc.get("net_income")),
        "rd": yi(inc.get("rd")),
        "sell": yi(inc.get("selling")),
        "admin": yi(inc.get("admin")),
        "epsBasic": inc.get("eps_basic"),
        "epsDiluted": inc.get("eps_diluted"),
        "totalAssets": yi(inc.get("total_assets")),
        "totalEquity": yi(inc.get("total_equity")),
        "operatingCf": yi(inc.get("operating_cf")),
        "freeCf": yi(inc.get("free_cf")),
        "_src": {"income": "openapi"},
    }
    # 派生利润率
    if rev and rev != 0:
        if row["gp"] is not None: row["grossMargin"] = round(row["gp"] / rev * 100, 2)
        if row["op"] is not None: row["opMargin"] = round(row["op"] / rev * 100, 2)
        if row["net"] is not None: row["netMargin"] = round(row["net"] / rev * 100, 2)
    # 收入构成 mix（来自 OpenAPI 主营构成；比 PDF 更权威）
    if bd_entry and bd_entry.get("mix"):
        mix = bd_entry["mix"]
        def ratio(k): return round(mix[k]["ratio"], 3) if k in mix and mix[k].get("ratio") is not None else None
        c, i, o = ratio("comm"), ratio("int"), ratio("oth")
        if None not in (c, i, o):
            row["mix"] = {"comm": c, "int": i, "oth": o}
            row["_src"]["mix"] = "openapi"
        # 各类收入金额（亿）
        if "comm" in mix: row["commissionRevenue"] = yi(mix["comm"].get("amt"))
        if "int" in mix: row["interestIncome"] = yi(mix["int"].get("amt"))
        if "oth" in mix: row["otherIncome"] = yi(mix["oth"].get("amt"))
    # 券商运营指标（OpenAPI 无：富途来自财报PDF，同业来自 SEC/IR 披露）
    if op_entry:
        f = op_entry.get("funded_accounts")
        row["funded"] = round(f / 10000, 4) if f is not None else None  # 万户
        nn = op_entry.get("net_new_funded_accounts")
        row["netNew"] = round(nn / 10000, 4) if nn is not None else None
        ca = op_entry.get("client_assets_mn")
        row["assets"] = round(ca / 1000, 3) if ca is not None else None  # 百万->十亿
        row["assetsBasis"] = op_entry.get("assets_basis")  # HOOD: auc / total_platform_assets
        tv = op_entry.get("trading_volume_mn")
        row["trading"] = round(tv / 1_000_000, 4) if tv is not None else None  # 百万->万亿
        mb = op_entry.get("margin_balance_mn")
        row["margin"] = round(mb / 1000, 3) if mb is not None else None  # 百万->十亿
        # 官方净入金（如 HOOD Net Deposits），优先作为 Net New AUM，比差分 proxy 更真
        nna = op_entry.get("net_new_aum_mn")
        if nna is not None:
            row["netNewAum"] = round(nna / 1000, 3)  # 百万->十亿
            row["netNewAumOfficial"] = True
        row["_src"]["operational"] = op_entry.get("source_url") and "disclosure" or "pdf"
        row["_opsrc"] = op_entry.get("source_url") or op_entry.get("source_file")
    # CAC = S&M / 净新增（若两者都有）；单位港元/户
    if row.get("sell") and row.get("netNew"):
        row["cac"] = round(row["sell"] * E8 / (row["netNew"] * 10000), 0)
    return row


def compute_derived_and_cac(rows):
    """按时间序补 netNew（期末funded差分）、netNewAum、cac。rows 为时间升序。"""
    for i, r in enumerate(rows):
        if i > 0:
            prev = rows[i - 1]
            if r.get("funded") is not None and prev.get("funded") is not None and r.get("netNew") is None:
                r["netNew"] = round(r["funded"] - prev["funded"], 4)
            if r.get("assets") is not None and prev.get("assets") is not None and not r.get("netNewAumOfficial"):
                r["netNewAum"] = round(r["assets"] - prev["assets"], 3)
        if r.get("cac") is None and r.get("sell") and r.get("netNew"):
            if r["netNew"] > 0:
                r["cac"] = round(r["sell"] * E8 / (r["netNew"] * 10000), 0)


def process_company(comp):
    ticker = comp["ticker"]
    raw = json.load(open(os.path.join(RAW, f"{ticker}.json"), encoding="utf-8"))
    op_records = {}
    op_source = None
    opf = os.path.join(RAW, f"{ticker}.operational.json")
    if os.path.exists(opf):
        opjson = json.load(open(opf, encoding="utf-8"))
        op_source = (opjson.get("meta") or {}).get("source")
        for r in opjson["records"]:
            op_records[r["period"]] = r
        # 若只有季度记录（如 HOOD），用各年 Q4 合成年度点（funded/assets 为时点值=年末；net_new 汇总）
        years = sorted({p[:4] for p in op_records if len(p) > 4})
        for y in years:
            if y in op_records:
                continue
            q4 = op_records.get(f"{y}Q4")
            if not q4:
                continue
            ann = dict(q4); ann["period"] = y; ann["period_type"] = "annual"
            qs = [op_records[f"{y}Q{k}"] for k in (1, 2, 3, 4) if f"{y}Q{k}" in op_records]
            nn = [q.get("net_new_aum_mn") for q in qs if q.get("net_new_aum_mn") is not None]
            if len(nn) == 4:
                ann["net_new_aum_mn"] = round(sum(nn), 1)
            op_records[y] = ann

    inc_annual, inc_quarterly = build_income_rows(raw, ticker)
    merge_balance_cashflow(raw, ticker, inc_annual, inc_quarterly)
    bd = build_breakdown(raw)

    def build_rows(inc_map, ptype):
        rows = []
        # op_records 的 period 键：annual='2025'，quarter='2025Q4'；看板行 p：annual='2025'，quarter='25Q4'
        for p in sorted(inc_map.keys(), key=lambda x: (int(x[:4]) if ptype == "annual" else (2000 + int(x[:2]), int(x[3])))):
            inc = inc_map[p]
            op_key = p if ptype == "annual" else f"20{p[:2]}{p[2:]}"  # 25Q4 -> 2025Q4
            rows.append(to_dashboard_row(inc, bd.get(p), op_records.get(op_key), ticker))
        compute_derived_and_cac(rows)
        return rows

    annual_rows = build_rows(inc_annual, "annual")
    quarterly_rows = build_rows(inc_quarterly, "quarter")

    # ---- 校验 ----
    report = {"ticker": ticker, "generated_at": now_iso(), "checks": [], "summary": {}}
    conf_counts = {"verified": 0, "single_source": 0, "conflict": 0, "missing": 0}

    def audit(rows, label):
        for r in rows:
            ok, issues = VAL.check_income_reconciliation(
                r.get("revenue"), r.get("cost"), r.get("gp"), r.get("net"))
            if not ok:
                report["checks"].append({"period": f"{label}:{r['p']}", "issues": issues})
        # 运营单调性（仅富途有）
        op_present = [r for r in rows if r.get("funded") is not None]
        # confidence 计数：收入类=openapi(verified)，运营类=pdf(single_source)
        for r in rows:
            if r.get("revenue") is not None: conf_counts["verified"] += 1
            if r.get("funded") is not None: conf_counts["single_source"] += 1

    audit(annual_rows, "annual")
    audit(quarterly_rows, "quarterly")

    # 全年≈四季度和（交易量）——富途运营指标跨期勾稽
    if comp.get("pdf_operational"):
        for a in annual_rows:
            year = a["p"]
            qs = [q for q in quarterly_rows if q["p"][:2] == year[2:]]
            ok, msg = VAL.cross_check_annual_vs_quarters(a, qs, "trading")
            if not ok:
                report["checks"].append({"period": f"annual:{year}", "issues": [msg], "severity": "info"})

    report["summary"] = {
        "annual_periods": len(annual_rows),
        "quarterly_periods": len(quarterly_rows),
        "confidence": conf_counts,
        "reconciliation_issues": len([c for c in report["checks"] if c.get("severity") != "info"]),
    }

    company_json = {
        "meta": {
            "ticker": ticker, "display": comp["display"], "display_en": comp.get("display_en"),
            "industry": comp["industry"], "listing": comp.get("listing"),
            "hk_listing": comp.get("hk_listing"),
            "currency": comp["report_currency"],
            "unit_note": "利润表金额=亿(报告币); AUM=十亿; 交易量=万亿; 融资余额=十亿; funded=万户; CAC=报告币/户",
            "generated_at": now_iso(),
            "sources": ["futu_openapi"] + ([op_source] if op_source else []),
            "has_operational": bool(op_records),
            "operational_source": op_source,
        },
        "annual": annual_rows,
        "quarterly": quarterly_rows,
        "valuation": extract_valuation(raw),
        "efficiency": extract_efficiency(raw),
    }
    return company_json, report


def extract_valuation(raw):
    out = {}
    for k in ("pe", "pb", "ps"):
        v = raw.get("valuation", {}).get(k)
        if not v or not isinstance(v, dict):
            continue
        tr = v.get("trend", {}) or {}
        out[k] = {
            "current": tr.get("current_value"),
            "average": tr.get("average_value"),
            "minus1sd": tr.get("avg_minus_1_stddev"),
            "plus1sd": tr.get("avg_plus_1_stddev"),
            "percentile": tr.get("valuation_percentile"),
            "forward": tr.get("forward_value"),
            "history": [
                {"d": h.get("time_stamp_str") or h.get("date"), "v": h.get("value"),
                 "ind": h.get("industry_value")}
                for h in (tr.get("historical_items") or [])
            ],
        }
    return out


def extract_efficiency(raw):
    eff = raw.get("efficiency", {})
    items = eff.get("item_list", []) if isinstance(eff, dict) else []
    return [
        {"period": it.get("period_text"), "employees": it.get("employee_num"),
         "incomePerCapita": it.get("income_per_capita"),
         "netProfitPerCapita": it.get("net_profit_per_capita")}
        for it in items
    ]


def main():
    reg = json.load(open(REGISTRY, encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(QUAL_DIR, exist_ok=True)
    index = {"default": reg.get("default"), "generated_at": now_iso(), "companies": []}

    for comp in reg["companies"]:
        raw_path = os.path.join(RAW, f"{comp['ticker']}.json")
        if not os.path.exists(raw_path):
            print(f"  [skip] {comp['ticker']} 无 raw 数据（先跑 fetch_openapi.py）")
            continue
        cj, report = process_company(comp)
        out = os.path.join(OUT_DIR, f"{comp['ticker']}.json")
        json.dump(cj, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(report, open(os.path.join(QUAL_DIR, f"{comp['ticker']}.report.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        index["companies"].append({
            "ticker": comp["ticker"], "display": comp["display"],
            "industry": comp["industry"], "listing": comp.get("listing"),
            "has_operational": cj["meta"]["has_operational"],
        })
        s = report["summary"]
        print(f"  {comp['ticker']:8} 年{s['annual_periods']} 季{s['quarterly_periods']} | "
              f"勾稽问题 {s['reconciliation_issues']} | conf {s['confidence']}")

    json.dump(index, open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"写入 {len(index['companies'])} 家公司 + index.json")

    # ---- 生成 file:// 兼容的 JS bundle（浏览器本地打开无法 fetch 本地 JSON）----
    write_js_bundle(reg, index)


def _year_of(p, ptype):
    return int(p[:4]) if ptype == "annual" else 2000 + int(p[:2])


def write_js_bundle(reg, index, min_year=2019):
    """把所有公司数据打进一个 window.DASHBOARD_DB，供 index.html 用 <script> 加载。
    为控制体积：只保留 min_year 及以后（看板展示范围）。"""
    fx_path = os.path.join(RAW, "fx_rates.json")
    fx = json.load(open(fx_path, encoding="utf-8")) if os.path.exists(fx_path) else None
    db = {"default": index.get("default"), "generated_at": now_iso(),
          "index": index["companies"], "companies": {}, "fx": fx}
    for comp in index["companies"]:
        t = comp["ticker"]
        cj = json.load(open(os.path.join(OUT_DIR, f"{t}.json"), encoding="utf-8"))
        cj["annual"] = [r for r in cj["annual"] if _year_of(r["p"], "annual") >= min_year]
        cj["quarterly"] = [r for r in cj["quarterly"] if _year_of(r["p"], "quarter") >= min_year]
        # 精简 valuation 历史（只留最近 ~1 年日频足够画趋势）
        for k, v in (cj.get("valuation") or {}).items():
            if isinstance(v, dict) and v.get("history"):
                v["history"] = v["history"][-260:]
        db["companies"][t] = cj
    js = "window.DASHBOARD_DB = " + json.dumps(db, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out = os.path.join(V2, "data", "dashboard_db.js")
    open(out, "w", encoding="utf-8").write(js)
    kb = len(js) / 1024
    print(f"写入 JS bundle {out} ({kb:.0f} KB)")


if __name__ == "__main__":
    main()
