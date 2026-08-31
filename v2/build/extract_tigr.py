#!/usr/bin/env python3
"""
同业运营指标提取器：UP Fintech / Tiger (TIGR)。数据源 SEC 6-K exhibit 99.1 的 Operating Highlights。

指标（对齐富途口径）：
  funded_accounts   <- Total number of customers with deposits（有入金客户，个）
  client_assets_mn  <- Total account balance（客户资产，百万美元）
  margin_balance_mn <- Total margin financing and securities lending balance（百万美元）
  trading_volume_mn <- Total trading volume（当季，百万美元）
  net_new_aum_mn    <- Net asset inflows（官方净入金，百万美元）
每个数字带 source_url。用法：python build/extract_tigr.py
"""
import re, json, os, time, html, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(HERE)
OUT = os.path.join(V2, "data", "raw", "US.TIGR.operational.json")
CIK = "1756699"; UA = "company-dashboard-research contact@example.com"
MONTHS = {m: i+1 for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"])}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "ignore")


def flatten(doc):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", doc)))


def detect_period(t):
    # 优先用发布标题 'Reports Unaudited Second Quarter 2025'（比 'quarter ended' 更不易误配）
    qmap = {"first":"Q1","second":"Q2","third":"Q3","fourth":"Q4"}
    m = re.search(r"(First|Second|Third|Fourth) Quarter(?: and Full[- ]Year)? (\d{4})", t)
    if m:
        return f"{m.group(2)}{qmap[m.group(1).lower()]}"
    m = re.search(r"quarter ended (\w+)\s+\d{1,2},?\s+(\d{4})", t)
    if m:
        mon = MONTHS.get(m.group(1)); q = {3:"Q1",6:"Q2",9:"Q3",12:"Q4"}.get(mon)
        return f"{m.group(2)}{q}" if q else None
    return None


def bn_to_mn(pat, t):
    m = re.search(pat, t)
    return round(float(m.group(1).replace(",", "")) * 1000, 1) if m else None


def extract(t):
    # funded: 先匹配带单位的 'to 1,315.4 thousand' / 'to 1.32 million'，再退回全数字 'to 1,192,700'
    funded = None
    m = re.search(r"customers with deposits?\b.{0,90}?\bto ([\d,.]+)\s*(thousand|million)", t)
    if m:
        funded = int(round(float(m.group(1).replace(",", "")) * {"thousand":1_000, "million":1_000_000}[m.group(2)]))
    else:
        m = re.search(r"customers with deposits?\b.{0,90}?\bto ([\d,]{5,})", t)
        if m:
            funded = int(m.group(1).replace(",", ""))
    assets = bn_to_mn(r"Total account balance\b.{0,80}?\bto US\$([\d.]+)\s*billion", t)
    margin = bn_to_mn(r"margin financing and securities lending balance\b.{0,80}?\bto US\$([\d.]+)\s*billion", t)
    tv = bn_to_mn(r"[Tt]otal trading volume\b.{0,80}?\b(?:to|was|of) US\$([\d.]+)\s*billion", t)
    naf = bn_to_mn(r"net asset inflows? of US\$([\d.]+)\s*billion", t)
    return {"funded_accounts": funded, "client_assets_mn": assets, "margin_balance_mn": margin,
            "trading_volume_mn": tv, "net_new_aum_mn": naf, "assets_basis": "total_account_balance"}


def main():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    r = sub["filings"]["recent"]; rows = list(zip(r["form"], r["filingDate"], r["accessionNumber"]))
    for af in sub["filings"].get("files", []):
        try:
            time.sleep(0.25); a = json.loads(get(f"https://data.sec.gov/submissions/{af['name']}"))
            rows += list(zip(a["form"], a["filingDate"], a["accessionNumber"]))
        except Exception as e:
            print("archive fail", e)
    sixks = [(dt, acc) for f, dt, acc in rows if f == "6-K"]
    print(f"共 {len(sixks)} 个 6-K，筛选季度业绩…")
    records = {}
    for dt, acc in sixks:
        accnd = acc.replace("-", "")
        try:
            time.sleep(0.2); full = get(f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt")
        except Exception:
            continue
        if "Operating Highlights" not in full and "account balance" not in full:
            continue
        m = re.search(r"<FILENAME>[^\n]*?ex99[^\n]*?\.htm(.*?)</DOCUMENT>", full, re.S | re.I)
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
        print(f"  {period}: funded={met['funded_accounts']} assets_mn={met['client_assets_mn']} tv={met['trading_volume_mn']}")
    recs = sorted(records.values(), key=lambda r: (int(r["period"][:4]), int(r["period"][5])))
    out = {"meta": {"ticker": "US.TIGR", "source": "SEC EDGAR 6-K exhibit 99.1 (Operating Highlights)",
                    "unit_money": "million_USD", "unit_accounts": "count",
                    "note": "funded_accounts=customers with deposits；client_assets=Total account balance；net_new_aum=官方Net asset inflows。逐点带 source_url。"},
           "records": recs}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n提取 {len(recs)} 期 -> {OUT}")


if __name__ == "__main__":
    main()
