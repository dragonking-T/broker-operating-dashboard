#!/usr/bin/env python3
"""
P3 兜底源（仅富途）：从本地财报文本提取 OpenAPI 不含的券商运营指标。

只提取运营指标（OpenAPI 没有的）：
  - funded_accounts（期末有资产账户，早期财报叫 paying clients，口径一致）
  - client_assets（期末客户资产 AUM）
  - daily_avg_client_assets（当期日均客户资产）
  - trading_volume（当期总交易额）
  - margin_balance（期末融资融券及证券借贷余额）
  - net_new_funded_accounts（当期净新增，若管理层文字披露）

关键防御（GPT 出错点）：每份财报只解析顶部 "Operational Highlights" 要点区，
这些要点**永远描述该财报自身周期**，不会把季度/年度混淆。同时记录原文出处行。
单位统一到：账户=户；金额=百万港元(mn HKD)，与 OpenAPI 对齐，便于跨源校验。

内部勾稽校验在本脚本只做单位换算合理性；跨源(与 OpenAPI)校验在 validate.py。

用法：python build/extract_futu_pdf.py [--json]
输出：data/raw/US.FUTU.operational.json
"""
import os, re, json, glob, argparse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
TXT_DIR = os.path.join(V2, "source-docs", "financial-results-text")
OUT = os.path.join(V2, "data", "raw", "US.FUTU.operational.json")

Q_WORD = {"first": "Q1", "second": "Q2", "third": "Q3", "fourth": "Q4"}


def parse_period_from_filename(fn):
    """从文件名判断这份财报的周期 (period, period_type)。
    Q4/Full Year 文件同时含 Q4 单季 + 全年，用 annual 作为该文件主周期。"""
    m = re.search(r"(First|Second|Third|Fourth) Quarter(?: and Full Year)? (\d{4})", fn)
    if not m:
        return None, None, None
    q = Q_WORD[m.group(1).lower()]
    year = m.group(2)
    is_annual_file = "Full Year" in fn
    if is_annual_file:
        # 该文件的"主记录"是全年；同时也能提取 Q4 单季
        return year, "annual", q
    return f"{year}{q}", "quarter", q


def to_mn_hkd(value, unit):
    """把 'HK$X.XX trillion/billion/million' 统一成百万港元。"""
    unit = unit.lower()
    scale = {"trillion": 1_000_000, "billion": 1_000, "million": 1}.get(unit)
    if scale is None:
        return None
    return round(value * scale, 3)


# --- 运营指标提取：只在顶部 Operational Highlights 区匹配 ---
# 数值+单位模式
NUM = r"([0-9][0-9,]*(?:\.[0-9]+)?)"
MONEY = NUM + r"\s*(trillion|billion|million)"


def extract_highlights_block(text):
    """截取顶部要点区：从 'Operational Highlights'/首个要点 到管理层引述前。"""
    # 管理层引述通常以 'Mr. ' 开头，截断到那之前
    m = re.search(r"Operational Highlights", text, re.IGNORECASE)
    if m:
        seg = text[m.end(): m.end() + 1400]
    else:
        cut = re.search(r"\n\s*(Mr\.|Ms\.)", text)
        seg = text[: cut.start()] if cut else text[:4000]
    return re.sub(r"\s+", " ", seg)


def find_funded(block):
    # funded accounts / paying clients 期末数（纯整数，无单位）；label 后 90 字符窗口内的 'to <int>'
    m = re.search(
        r"[Tt]otal number of (?:funded accounts|paying clients)[0-9]*\b.{0,90}?\b(?:to|was|were|reached)\s+([0-9][0-9,]{4,})",
        block)
    if m:
        return int(m.group(1).replace(",", "")), m.group(0).strip()
    return None, None


def find_money_metric(block, label_pat, window=120):
    """匹配形如 '<label> ... to HK$X.XX trillion' 的期末/当期金额（label 后窗口内）。"""
    p = label_pat + r"\b.{0,%d}?\b(?:to|was|were|of)\s+HK\$?\s*" % window + MONEY
    m = re.search(p, block, re.IGNORECASE | re.S)
    if m:
        val = float(m.group(1).replace(",", ""))
        return to_mn_hkd(val, m.group(2)), m.group(0).strip()
    return None, None


def find_trading_volume(block, want_annual, year):
    """交易量是当期流量。年报文件里同时有 Q4 和全年两句，务必按需取。
    全年句式: 'Total trading volume in <year> increased ... to HK$X trillion'
    季度句式: 'Total trading volume in the <n> quarter of <year> ... to HK$X ...'"""
    if want_annual:
        m = re.search(
            r"[Tt]otal trading volume in %s\b.{0,80}?\b(?:to|was|were)\s+HK\$?\s*%s" % (year, MONEY),
            block, re.S)
        if m:
            return to_mn_hkd(float(m.group(1).replace(",", "")), m.group(2)), m.group(0).strip()
        return None, None
    # 季度：优先取带 'in the ... quarter' 的那句（value-after 或 value-first）
    m = re.search(
        r"[Tt]otal trading volume in the\b.{0,80}?\b(?:to|was|were)\s+HK\$?\s*%s" % MONEY, block, re.S)
    if m:
        return to_mn_hkd(float(m.group(1).replace(",", "")), m.group(2)), m.group(0).strip()
    # value-first 且 'in the quarter' 在数值之后（如 2019Q1: 'was HK$223.8 billion in the first quarter'）
    m = re.search(
        r"[Tt]otal trading volume\b.{0,40}?\b(?:to|was|were)\s+HK\$?\s*%s\s+in the" % MONEY, block, re.S)
    if m:
        return to_mn_hkd(float(m.group(1).replace(",", "")), m.group(2)), m.group(0).strip()
    # 早期季度财报没有 'in the quarter' 措辞，退回通用
    return find_money_metric(block, r"[Tt]otal trading volume")


def find_net_new(block):
    # "added over NNN thousand net new funded accounts" (管理层引述里；此处在 block 外，返回 None 交给后续)
    m = re.search(r"added (?:over |approximately )?" + NUM + r"\s*(thousand|million)?\s*net new funded accounts", block, re.IGNORECASE)
    if m:
        val = float(m.group(1).replace(",", ""))
        unit = (m.group(2) or "").lower()
        mult = {"thousand": 1_000, "million": 1_000_000, "": 1}[unit]
        return int(val * mult), m.group(0).strip()
    return None, None


def extract_file(path):
    fn = os.path.basename(path)
    period, ptype, qtag = parse_period_from_filename(fn)
    if not period:
        return []
    text = open(path, encoding="utf-8", errors="ignore").read()
    block = extract_highlights_block(text)
    year = period[:4] if ptype == "annual" else period[:4]

    def rec(period, ptype):
        want_annual = (ptype == "annual")
        funded, s_funded = find_funded(block)
        ca, s_ca = find_money_metric(block, r"[Tt]otal client assets")
        daca, s_daca = find_money_metric(block, r"[Dd]aily average client assets")
        tv, s_tv = find_trading_volume(block, want_annual, year)
        mb, s_mb = find_money_metric(block, r"[Mm]argin financing and securities lending balance")
        # net_new：管理层引述里的"added over N net new"是**全年**口径，只给年报记录用；
        # 季度(含从年报文件拆出的 Q4)的净新增由 build.py 用期末 funded 差分推导，避免年度值污染季度。
        if want_annual:
            nn, s_nn = find_net_new(text)
        else:
            nn, s_nn = None, None
        return {
            "period": period,
            "period_type": ptype,
            "source_file": fn,
            "funded_accounts": funded,
            "client_assets_mn": ca,
            "daily_avg_client_assets_mn": daca,
            "trading_volume_mn": tv,
            "margin_balance_mn": mb,
            "net_new_funded_accounts": nn,
            "_evidence": {k: v for k, v in {
                "funded": s_funded, "client_assets": s_ca,
                "daily_avg": s_daca, "trading_volume": s_tv,
                "margin_balance": s_mb, "net_new": s_nn}.items() if v},
        }

    out = []
    # 主记录（季度文件=该季度；年报文件=全年）
    out.append(rec(period, ptype))
    # Full-Year 文件里同时含 Q4 单季：funded/AUM/margin 为年末时点值(=Q4末，同值)，
    # trading 为"in the fourth quarter"当季值。补一条 <year>Q4 记录，填补季度视图 Q4 缺口。
    if ptype == "annual":
        out.append(rec(f"{year}Q4", "quarter"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(TXT_DIR, "*.txt")))
    records = []
    for f in files:
        records.extend(extract_file(f))

    # 排序
    def sortkey(r):
        p = r["period"]
        if r["period_type"] == "annual":
            return (int(p), 4)
        y = int(p[:4]); q = int(p[5])
        return (y, q)
    records.sort(key=sortkey)

    result = {
        "meta": {"ticker": "US.FUTU", "source": "local_financial_report_text",
                 "unit_money": "million_HKD", "unit_accounts": "count",
                 "extracted_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
                 "note": "仅提取 OpenAPI 不含的券商运营指标；每份财报只解析顶部 Operational Highlights，避免季度/年度混淆"},
        "records": records,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(result, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 摘要
    filled = lambda k: sum(1 for r in records if r.get(k) is not None)
    print(f"提取 {len(records)} 期。")
    for k in ["funded_accounts", "client_assets_mn", "trading_volume_mn", "margin_balance_mn", "net_new_funded_accounts"]:
        print(f"  {k}: {filled(k)}/{len(records)} 有值")
    print(f"写入 {OUT}")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
