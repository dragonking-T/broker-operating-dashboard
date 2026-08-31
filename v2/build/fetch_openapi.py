#!/usr/bin/env python3
"""
P0 数据源：从 Futu OpenAPI 拉取各公司权威财务数据。

对每家公司拉取：
  - 三大表 + 关键指标（利润表/资产负债表/现金流量表/MainIndex），年报+单季报，全历史分页
  - 主营构成（业务维度 + 地区维度），逐个财报期
  - 估值详情（PE/PB/PS + 历史 + 分位）
  - 经营效率（员工数 / 人均营收利润）
  - 公司概况

输出原始规范化 JSON 到 data/raw/<TICKER>.json（缓存，供 build.py 消费）。
不做单位换算、不做派生指标——那是 build.py 的职责。保留 field_id + display_name + yoy。

用法：
  python build/fetch_openapi.py                # 全部公司
  python build/fetch_openapi.py US.FUTU        # 指定公司
  python build/fetch_openapi.py --no-breakdown # 跳过主营构成(省时)
"""
import json, os, sys, time, argparse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
RAW_DIR = os.path.join(V2, "data", "raw")
REGISTRY = os.path.join(HERE, "companies.json")

HOST = os.getenv("FUTU_OPEND_HOST", "127.0.0.1")
PORT = int(os.getenv("FUTU_OPEND_PORT", "11111"))

# 接口限制 30 次/30 秒 -> 每次调用后至少间隔 1.1s
PACE = 1.1

STATEMENTS = {
    "income": 1,      # 利润表
    "balance": 2,     # 资产负债表
    "cashflow": 3,    # 现金流量表
    "main_index": 4,  # 关键指标
}


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


class Pacer:
    def __init__(self, pace=PACE):
        self.pace = pace
        self.last = 0.0

    def wait(self):
        import time as _t
        dt = _t.monotonic() - self.last
        if dt < self.pace:
            _t.sleep(self.pace - dt)
        self.last = _t.monotonic()


def fetch_statement(ctx, code, statement_type, pacer, RET_OK):
    """拉某类报表的全历史（年报+单季报, financial_type=10），分页直到取尽。"""
    all_reports = []
    structure = {}
    next_key = None
    for _ in range(20):  # 上限 20 页保护
        pacer.wait()
        ret, data = ctx.get_financials_statements(
            code, statement_type=statement_type, financial_type=10,
            next_key=next_key, num=50)
        if ret != RET_OK:
            print(f"    [warn] {code} statement={statement_type} 失败: {data}")
            break
        for e in data.get("structure_list", []):
            structure[e["field_id"]] = e.get("display_name") or f"字段{e['field_id']}"
        for rpt in data.get("report_list", []):
            items = {}
            for it in rpt.get("item_list", []):
                items[it["field_id"]] = {
                    "name": it.get("display_name"),
                    "v": it.get("data"),
                    "yoy": it.get("yoy"),
                    "qoq": it.get("qoq"),
                }
            all_reports.append({
                "period": rpt.get("period_text"),
                "date": rpt.get("date_time_str"),
                "fiscal_year": rpt.get("fiscal_year"),
                "financial_type": rpt.get("financial_type"),
                "currency_code": rpt.get("currency_code"),
                "accounting_standards": rpt.get("accounting_standards"),
                "auditor_report": rpt.get("auditor_report"),
                "items": items,
            })
        next_key = data.get("next_key")
        if not next_key or str(next_key) == "-1":
            break
    return {"structure": structure, "reports": all_reports}


def fetch_breakdown(ctx, code, pacer, RET_OK):
    """主营构成：先取一次拿 screen_date_list，再逐期拉 (业务+地区维度都在 breakdown_list)。"""
    pacer.wait()
    ret, data = ctx.get_financials_revenue_breakdown(code)
    if ret != RET_OK:
        print(f"    [warn] {code} breakdown 首拉失败: {data}")
        return {"periods": []}
    dates = data.get("screen_date_list", []) or []
    out = []
    # screen_date_list 每项含 date/financial_type/period_text 之类；逐期拉
    seen = set()
    for d in dates:
        date_val = d.get("date") if isinstance(d, dict) else d
        ftype = d.get("financial_type") if isinstance(d, dict) else None
        key = (date_val, ftype)
        if key in seen:
            continue
        seen.add(key)
        pacer.wait()
        r2, d2 = ctx.get_financials_revenue_breakdown(code, date=date_val, financial_type=ftype)
        if r2 != RET_OK:
            continue
        out.append({
            "period": d2.get("period"),
            "currency_code": d2.get("currency_code"),
            "breakdown_list": d2.get("breakdown_list", []),
        })
    return {"periods": out}


def to_records(x):
    """把 SDK 返回（dict 或 DataFrame）统一成 list[dict]。"""
    if x is None:
        return []
    if isinstance(x, dict):
        return x
    if hasattr(x, "to_dict"):
        try:
            return x.to_dict(orient="records")
        except TypeError:
            return x.to_dict()
    return x


def fetch_valuation(ctx, code, pacer, RET_OK):
    # valuation_type 为整数：1=PE, 2=PB, 3=PS（SDK 无枚举，直接传 int）
    out = {}
    for label, vt in (("pe", 1), ("pb", 2), ("ps", 3)):
        pacer.wait()
        try:
            ret, data = ctx.get_valuation_detail(code, valuation_type=vt)
        except Exception as e:
            print(f"    [warn] {code} valuation {label} 异常: {e}")
            continue
        if ret != RET_OK:
            continue
        out[label] = to_records(data)
    return out


def fetch_efficiency(ctx, code, pacer, RET_OK):
    pacer.wait()
    ret, data = ctx.get_company_operational_efficiency(code, num=50)
    if ret != RET_OK:
        return []
    return to_records(data)


def fetch_profile(ctx, code, pacer, RET_OK):
    pacer.wait()
    ret, data = ctx.get_company_profile(code)
    if ret != RET_OK:
        return {}
    rec = to_records(data)
    return rec


def fetch_fx_rates(ctx, pacer, RET_OK):
    """用 OpenAPI 的 currency_code 换算能力反推当前汇率（以 FUTU 最新年报总收入为基准）。
    返回 per-1-unit 换算表，如 {'HKD':{'HKD':1,'USD':0.1285,'CNY':0.8992}, ...}"""
    def rev(cur):
        pacer.wait()
        ret, d = ctx.get_financials_statements("US.FUTU", statement_type=1,
                                               financial_type=7, currency_code=cur, num=1)
        if ret != RET_OK or not d.get("report_list"):
            return None
        it = {i["field_id"]: i["data"] for i in d["report_list"][0]["item_list"]}
        return it.get(8002)
    base = {c: rev(c) for c in ("HKD", "USD", "CNY")}
    if not base.get("HKD"):
        return None
    # rate[src][dst] = dst_value/src_value
    rates = {}
    for src in ("HKD", "USD", "CNY"):
        rates[src] = {}
        for dst in ("HKD", "USD", "CNY"):
            if base.get(src) and base.get(dst):
                rates[src][dst] = round(base[dst] / base[src], 6)
    return rates


def fetch_company(ctx, comp, pacer, RET_OK, do_breakdown=True):
    code = comp["ticker"]
    print(f"  -> {code} ({comp['display']})")
    result = {
        "meta": {**comp, "fetched_at": now_iso(), "source": "futu_openapi",
                 "opend": f"{HOST}:{PORT}"},
        "statements": {},
        "revenue_breakdown": {},
        "valuation": {},
        "efficiency": [],
        "profile": {},
    }
    for name, st in STATEMENTS.items():
        result["statements"][name] = fetch_statement(ctx, code, st, pacer, RET_OK)
        n = len(result["statements"][name]["reports"])
        print(f"     {name}: {n} 期")
    if do_breakdown:
        result["revenue_breakdown"] = fetch_breakdown(ctx, code, pacer, RET_OK)
        print(f"     revenue_breakdown: {len(result['revenue_breakdown'].get('periods', []))} 期")
    result["valuation"] = fetch_valuation(ctx, code, pacer, RET_OK)
    print(f"     valuation: {list(result['valuation'].keys())}")
    result["efficiency"] = fetch_efficiency(ctx, code, pacer, RET_OK)
    result["profile"] = fetch_profile(ctx, code, pacer, RET_OK)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tickers", nargs="*", help="指定 ticker，如 US.FUTU；不填=全部")
    ap.add_argument("--no-breakdown", action="store_true", help="跳过主营构成")
    args = ap.parse_args()

    reg = json.load(open(REGISTRY, encoding="utf-8"))
    companies = reg["companies"]
    if args.tickers:
        want = set(args.tickers)
        companies = [c for c in companies if c["ticker"] in want]
        if not companies:
            print(f"未匹配到公司: {args.tickers}"); sys.exit(1)

    os.makedirs(RAW_DIR, exist_ok=True)

    from futu import OpenQuoteContext, RET_OK
    ctx = OpenQuoteContext(host=HOST, port=PORT)
    pacer = Pacer()
    try:
        for comp in companies:
            data = fetch_company(ctx, comp, pacer, RET_OK, do_breakdown=not args.no_breakdown)
            out = os.path.join(RAW_DIR, f"{comp['ticker']}.json")
            json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"     写入 {out}")
        # 汇率（只在拉全量或未指定单一公司时刷新；单独拉一家时沿用旧汇率）
        if not args.tickers or len(companies) > 1:
            fx = fetch_fx_rates(ctx, pacer, RET_OK)
            if fx:
                json.dump({"rates": fx, "fetched_at": now_iso(), "source": "futu_openapi_currency_code"},
                          open(os.path.join(RAW_DIR, "fx_rates.json"), "w", encoding="utf-8"),
                          ensure_ascii=False, indent=1)
                print(f"     写入 汇率 fx_rates.json: 1USD={fx['USD']['HKD']}HKD / {fx['USD']['CNY']}CNY")
    finally:
        ctx.close()
    print("完成。")


if __name__ == "__main__":
    main()
