#!/usr/bin/env python3
"""
同业运营指标提取器：Charles Schwab (SCHW)。数据源 SEC 8-K 季度业绩 exhibit 99.1。

指标（对齐富途口径）：
  funded_accounts   <- Active brokerage accounts（活跃经纪账户，个；财报表中单位=千）
  client_assets_mn  <- Total client assets（客户总资产，百万美元；财报以万亿披露）
  net_new_aum_mn    <- Core net new assets（核心净新增资产，百万美元）
每个数字带 source_url。用法：python build/extract_schw.py
"""
import re, json, os, time, html, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(HERE)
OUT = os.path.join(V2, "data", "raw", "US.SCHW.operational.json")
CIK = "316709"; UA = "company-dashboard-research contact@example.com"
MONTHS = {m: i+1 for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"])}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "ignore")


def flatten(doc):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", doc)))


def detect_period(t):
    m = re.search(r"quarter ended (\w+)\s+\d{1,2},?\s+(\d{4})", t)
    if m:
        mon = MONTHS.get(m.group(1)); q = {3:"Q1",6:"Q2",9:"Q3",12:"Q4"}.get(mon)
        if q:
            return f"{m.group(2)}{q}"
    qmap = {"first":"Q1","second":"Q2","third":"Q3","fourth":"Q4"}
    m = re.search(r"(First|Second|Third|Fourth) Quarter (\d{4})", t)
    if m:
        return f"{m.group(2)}{qmap[m.group(1).lower()]}"
    # 月度活动报告用 'Month ended' -> 非季度，返回 None（跳过）
    return None


def extract(t):
    # client assets: 'Total client assets increased ... to (a record) $10.76 trillion'
    assets_mn = None
    m = re.search(r"Total client assets\b.{0,90}?\b(?:to|of|were|was|reached)\s+(?:a record\s+)?\$([\d.,]+)\s*(trillion|billion)", t)
    if m:
        v = float(m.group(1).replace(",", ""))
        assets_mn = round(v * (1_000_000 if m.group(2) == "trillion" else 1000), 1)
    # active brokerage accounts（表行，单位千）：label 后跳过百分比，取首个≥5位数
    funded = None
    m = re.search(r"Active brokerage accounts\b(?:\s*\(in thousands\))?(?:\s*\(?[\d.]+\)?\s*%?\s*){0,3}?([\d,]{5,})", t)
    if m:
        funded = int(m.group(1).replace(",", "")) * 1000  # 千 -> 个
    # core net new assets: '$80.3 billion'
    naf = None
    m = re.search(r"Core net new assets of \$([\d.,]+)\s*billion", t)
    if m:
        naf = round(float(m.group(1).replace(",", "")) * 1000, 1)
    return {"funded_accounts": funded, "client_assets_mn": assets_mn,
            "net_new_aum_mn": naf, "assets_basis": "total_client_assets"}


def main():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    r = sub["filings"]["recent"]; rows = list(zip(r["form"], r["filingDate"], r["accessionNumber"]))
    # SCHW 为月度高频申报者：不并归档（归档全是 pre-2019 老件，看板只需 2019+）
    eightks = [(dt, acc) for f, dt, acc in rows if f == "8-K" and dt >= "2019-01"]
    eightks.sort(reverse=True)  # 新->旧
    print(f"共 {len(eightks)} 个 8-K(2019+)，筛选季度业绩…")
    records = {}
    misses = 0
    for dt, acc in eightks:
        mo = int(dt[5:7])
        if mo not in (1, 2, 4, 5, 7, 8, 10, 11):
            continue
        if misses > 120:  # SCHW 月度件多，放宽早停阈值
            break
        accnd = acc.replace("-", "")
        try:
            time.sleep(0.18); full = get(f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt")
        except Exception:
            continue
        if "Total client assets" not in full or "Active brokerage accounts" not in full:
            misses += 1; continue
        m = re.search(r"<FILENAME>[^\n]*?(?:ex99|exhibit99|ex-99)[^\n]*?\.htm(.*?)</DOCUMENT>", full, re.S | re.I)
        t = flatten(m.group(1) if m else full)
        # 期间：先看 exhibit，再看整份提交（8-K 封面常含 'quarter ended'）
        period = detect_period(t) or detect_period(flatten(full))
        if not period:
            misses += 1; continue
        met = extract(t)
        if met["funded_accounts"] is None and met["client_assets_mn"] is None:
            misses += 1; continue
        misses = 0
        src = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt"
        met.update({"period": period, "period_type": "quarter", "source_url": src, "filing_date": dt})
        records.setdefault(period, met)
        print(f"  {period}: funded={met['funded_accounts']} assets_mn={met['client_assets_mn']} netnew={met['net_new_aum_mn']}")
    recs = sorted(records.values(), key=lambda r: (int(r["period"][:4]), int(r["period"][5])))
    out = {"meta": {"ticker": "US.SCHW", "source": "SEC EDGAR 8-K exhibit 99.1",
                    "unit_money": "million_USD", "unit_accounts": "count",
                    "note": "funded_accounts=Active brokerage accounts（活跃经纪账户）；client_assets=Total client assets；net_new_aum=Core net new assets。逐点带 source_url。"},
           "records": recs}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n提取 {len(recs)} 期 -> {OUT}")


if __name__ == "__main__":
    main()
