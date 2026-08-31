#!/usr/bin/env python3
"""
同业运营指标提取器（HOOD 试点）：从 SEC 8-K 季度业绩 exhibit 99.1 抓 Robinhood 运营指标。

指标（对齐富途口径）：
  - funded_accounts  <- Funded Customers（资金客户，单位：个）
  - client_assets_mn <- Assets Under Custody (AUC) / 2025 起 Total Platform Assets（百万美元）
  - net_new_aum_mn   <- Net Deposits（净入金，百万美元）—— 官方净入金，比富途的差分 proxy 更真
  - arpu_usd         <- ARPU（美元）
口径变化：2025 起主口径从 AUC 改为 Total Platform Assets（含 TradePMR），已在 note 标注。
2019–2020（IPO 前无 8-K）用 S-1 披露的季度 AUC / 累计资金账户补齐。

来源：SEC EDGAR，每个数字带 source_url。
用法：python build/extract_hood.py
输出：data/raw/US.HOOD.operational.json
"""
import re, json, os, time, html, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
OUT = os.path.join(V2, "data", "raw", "US.HOOD.operational.json")
CIK = "1783879"
UA = "company-dashboard-research contact@example.com"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")


def flatten(doc):
    t = re.sub(r"<[^>]+>", " ", doc)
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t)


MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}


def detect_period(t):
    """从 'for the ... quarter ... which ended June 30, 2025' 定位报告期。"""
    m = re.search(r"which ended (\w+)\s+\d{1,2},?\s+(\d{4})", t)
    if not m:
        m = re.search(r"quarter(?: and (?:full year|fiscal year))? ended (\w+)\s+\d{1,2},?\s+(\d{4})", t)
    if not m:
        return None
    mon = MONTHS.get(m.group(1)); yr = int(m.group(2))
    if not mon:
        return None
    q = {3: "Q1", 6: "Q2", 9: "Q3", 12: "Q4"}.get(mon)
    return f"{yr}{q}" if q else None


def num(pat, t):
    m = re.search(pat, t)
    return float(m.group(1).replace(",", "")) if m else None


def extract_metrics(t):
    """从 99.1 prose 抽取当期指标。多措辞容错。"""
    # Funded Customers [可选括号说明] (increased/…) ... to X million
    # 允许 label 与动词间夹一段括号注释（如 '(previously Net Cumulative Funded Accounts, ...)'）
    # 2023 起叫 Funded Customers；2021-2022 叫 Net Cumulative Funded Accounts（同一指标，口径连续）
    # [^•] 限定不跨 bullet，避免误抓下一条(如 MAU)的数值
    LBL = r"(?:Funded Customers|Net Cumulative Funded Accounts)"
    verb = r"(?:increased|decreased|grew|rose)"
    funded_m = num(LBL + r"(?:\s*\([^)]*\))?\s*" + verb + r"[^•]{0,140}?\bto ([\d.]+)\s*million", t)
    if funded_m is None:  # 'were/was 22.9 million'（值紧跟动词）
        funded_m = num(LBL + r"(?:\s*\([^)]*\))?\s*(?:were|was|reached|totaled)\s+(?:approximately\s+)?([\d.]+)\s*million", t)
    if funded_m is None:
        funded_m = num(r"([\d.]+)\s*million " + LBL, t)
    funded = int(round(funded_m * 1_000_000)) if funded_m is not None else None
    # Total Platform Assets 优先（2025 起），否则 AUC；单位十亿美元 -> 百万
    tpa = num(r"Total Platform Assets[^.]*?\bto \$([\d.]+)\s*billion", t)
    auc = num(r"(?:Assets Under Custody|AUC)[^.]*?\bto \$([\d.]+)\s*billion", t)
    assets_bn = tpa if tpa is not None else auc
    assets_mn = round(assets_bn * 1000, 1) if assets_bn is not None else None
    assets_basis = "total_platform_assets" if tpa is not None else ("auc" if auc is not None else None)
    netdep = num(r"Net Deposits were \$([\d.]+)\s*billion", t)
    netdep_mn = round(netdep * 1000, 1) if netdep is not None else None
    arpu = num(r"ARPU[^.]*?\bto \$([\d.]+)", t)
    return {"funded_accounts": funded, "client_assets_mn": assets_mn,
            "assets_basis": assets_basis, "net_new_aum_mn": netdep_mn,
            "arpu_usd": round(arpu, 2) if arpu else None}


# IPO 前（2019–2020），来自 S-1（2021-07，CIK 1783879）披露的季度数据；单位对齐
# 参考：Robinhood S-1, Assets Under Custody & Net Cumulative Funded Accounts
S1_URL = "https://www.sec.gov/Archives/edgar/data/1783879/000162828021013318/robinhoods-1.htm"
PRE_IPO = [
    # period, funded(累计资金账户,百万->个), AUC(百万美元)
    ("2019Q4", 5_100_000, 14135.6),
    ("2020Q4", 12_500_000, 62978.5),
    ("2020Q2", 7_200_000, 19220.1),   # S-1 亦披露 2020Q2/2021Q1 等
]


def main():
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json"))
    r = sub["filings"]["recent"]
    rows = list(zip(r["form"], r["filingDate"], r["accessionNumber"]))
    # 合并历史归档（recent 上限约1000条，2021 等早期在 archive 文件里）
    for af in sub["filings"].get("files", []):
        try:
            time.sleep(0.25)
            arch = json.loads(get(f"https://data.sec.gov/submissions/{af['name']}"))
            rows += list(zip(arch["form"], arch["filingDate"], arch["accessionNumber"]))
        except Exception as e:
            print(f"  [warn] archive {af['name']} 失败 {e}")
    eightks = [(dt, acc) for f, dt, acc in rows if f == "8-K"]
    print(f"共 {len(eightks)} 个 8-K，筛选季度业绩发布…")

    records = {}
    for dt, acc in eightks:
        mo = int(dt[5:7])
        if mo not in (1, 2, 4, 5, 7, 8, 10, 11):  # 业绩发布窗口
            continue
        accnd = acc.replace("-", "")
        try:
            time.sleep(0.25)
            full = get(f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt")
        except Exception as e:
            print(f"  [warn] {acc} 拉取失败 {e}"); continue
        if "Key Performance Metrics" not in full and "Funded Customers" not in full:
            continue
        m = re.search(r"<FILENAME>[^\n]*?(?:exhibit991|ex991|ex-991)[^\n]*?(.*?)</DOCUMENT>", full, re.S | re.I)
        doc = m.group(1) if m else full
        t = flatten(doc)
        period = detect_period(t)
        if not period:
            continue
        met = extract_metrics(t)
        if met["funded_accounts"] is None and met["client_assets_mn"] is None:
            continue
        src = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accnd}/{acc}.txt"
        met.update({"period": period, "period_type": "quarter", "source_url": src, "filing_date": dt})
        # 若同期已存在，保留先到的（较新的 8-K 可能重述，通常一致）
        records.setdefault(period, met)
        print(f"  {period}: funded={met['funded_accounts']} assets_mn={met['client_assets_mn']} basis={met['assets_basis']}")

    # 补 IPO 前
    for period, funded, auc in PRE_IPO:
        records.setdefault(period, {"period": period, "period_type": "quarter",
                                    "funded_accounts": funded, "client_assets_mn": auc,
                                    "assets_basis": "auc", "net_new_aum_mn": None, "arpu_usd": None,
                                    "source_url": S1_URL, "filing_date": "2021-07"})

    recs = sorted(records.values(), key=lambda r: (int(r["period"][:4]), int(r["period"][5])))
    out = {"meta": {"ticker": "US.HOOD", "source": "SEC EDGAR 8-K exhibit 99.1 + S-1",
                    "unit_money": "million_USD", "unit_accounts": "count",
                    "note": "funded_accounts=Funded Customers；client_assets=AUC(至2024)/Total Platform Assets(2025起，assets_basis标注)；net_new_aum=官方Net Deposits。逐点带 source_url。"},
           "records": recs}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n提取 {len(recs)} 期 -> {OUT}")


if __name__ == "__main__":
    main()
