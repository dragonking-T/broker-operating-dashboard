#!/usr/bin/env python3
"""
同业运营指标提取器：Interactive Brokers (IBKR)。数据源 SEC 8-K 季度业绩 exhibit 99.1。

指标（对齐富途口径）：
  funded_accounts   <- Customer accounts（客户账户，个）
  client_assets_mn  <- Customer equity（客户权益/客户资产，百万美元）
每个数字带 source_url。用法：python build/extract_ibkr.py
"""
import re, json, os, time, html, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(HERE)
OUT = os.path.join(V2, "data", "raw", "US.IBKR.operational.json")
CIK = "1381197"; UA = "company-dashboard-research contact@example.com"
MONTHS = {m: i+1 for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"])}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "ignore")


def flatten(doc):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", doc)))


def detect_period(t):
    m = re.search(r"quarter ended (\w+)\s+\d{1,2},?\s+(\d{4})", t)
    if not m:
        m = re.search(r"(?:fourth quarter and full[- ]year|year ended) \w* ?(\w+)?\s*\d{0,2},?\s*(\d{4})", t)
    if not m:
        return None
    mon = MONTHS.get(m.group(1)) if m.group(1) else None
    q = {3:"Q1",6:"Q2",9:"Q3",12:"Q4"}.get(mon)
    return f"{m.group(2)}{q}" if q else None


def scale_million(numstr, unit):
    return int(round(float(numstr.replace(",", "")) * {"thousand":1_000, "million":1_000_000, "billion":1_000_000_000}[unit]))


def extract(t):
    funded = None
    m = re.search(r"Customer accounts\b.{0,80}?\bto ([\d.,]+)\s*(thousand|million|billion)", t)
    if m:
        funded = scale_million(m.group(1), m.group(2))
    assets_mn = None
    m = re.search(r"Customer equity\b.{0,80}?\bto \$([\d.,]+)\s*(billion|million)", t)
    if m:
        v = float(m.group(1).replace(",", ""))
        assets_mn = round(v * (1000 if m.group(2) == "billion" else 1), 1)
    return {"funded_accounts": funded, "client_assets_mn": assets_mn,
            "assets_basis": "customer_equity"}


def main():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    r = sub["filings"]["recent"]; rows = list(zip(r["form"], r["filingDate"], r["accessionNumber"]))
    for af in sub["filings"].get("files", []):
        try:
            time.sleep(0.25); a = json.loads(get(f"https://data.sec.gov/submissions/{af['name']}"))
            rows += list(zip(a["form"], a["filingDate"], a["accessionNumber"]))
        except Exception as e:
            print("archive fail", e)
    eightks = [(dt, acc) for f, dt, acc in rows if f == "8-K"]
    print(f"共 {len(eightks)} 个 8-K，筛选季度业绩…")
    records = {}
    for dt, acc in eightks:
        accnd = acc.replace("-", "")
        try:
            time.sleep(0.18); full = get(f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt")
        except Exception:
            continue
        if "Customer accounts" not in full or "Customer equity" not in full:
            continue
        m = re.search(r"<FILENAME>[^\n]*?(?:ex99|exhibit99|ex-99)[^\n]*?\.htm(.*?)</DOCUMENT>", full, re.S | re.I)
        t = flatten(m.group(1) if m else full)
        period = detect_period(t)
        if not period:
            continue
        met = extract(t)
        if met["funded_accounts"] is None and met["client_assets_mn"] is None:
            continue
        src = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt"
        met.update({"period": period, "period_type": "quarter", "source_url": src, "filing_date": dt})
        records.setdefault(period, met)
        print(f"  {period}: funded={met['funded_accounts']} assets_mn={met['client_assets_mn']}")
    recs = sorted(records.values(), key=lambda r: (int(r["period"][:4]), int(r["period"][5])))
    out = {"meta": {"ticker": "US.IBKR", "source": "SEC EDGAR 8-K exhibit 99.1",
                    "unit_money": "million_USD", "unit_accounts": "count",
                    "note": "funded_accounts=Customer accounts；client_assets=Customer equity（客户权益）。逐点带 source_url。"},
           "records": recs}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n提取 {len(recs)} 期 -> {OUT}")


if __name__ == "__main__":
    main()
