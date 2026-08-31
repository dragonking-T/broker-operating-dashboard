#!/usr/bin/env python3
"""交叉校验与内部勾稽。

validate_openapi_income(rec): 对单期利润表做内部勾稽（毛利=收入-成本；净利率合理）。
cross_check_pdf_vs_openapi(pdf_rec, api_rec): 富途 PDF 运营记录里若含收入类字段，
    与 OpenAPI 同期比对——但本项目 PDF 只提运营指标（OpenAPI 没有的），
    所以真正的跨源校验是：用 OpenAPI 的收入/净利作为该期"锚"，确认 PDF 记录的
    period 对齐正确（防止把季度错配成年度）。这里用 funded/AUM 的单调性 + 量纲合理性兜底。

confidence 规则见 assign_confidence。
"""


def pct_diff(a, b):
    if a is None or b is None or b == 0:
        return None
    return abs(a - b) / abs(b)


def check_income_reconciliation(revenue, total_cost, gross_profit, net_income, tol=0.015):
    """毛利勾稽 + 净利率合理性。返回 (ok, issues[])。"""
    issues = []
    if None not in (revenue, total_cost, gross_profit):
        implied_gp = revenue - total_cost
        d = pct_diff(implied_gp, gross_profit)
        if d is not None and d > tol:
            issues.append(f"毛利勾稽不符: 收入-成本={implied_gp:.0f} vs 毛利={gross_profit:.0f} (差{d*100:.1f}%)")
    if None not in (net_income, revenue) and revenue > 0:
        nm = net_income / revenue
        if nm > 1.5 or nm < -1.5:
            issues.append(f"净利率异常: {nm*100:.0f}%")
    return (len(issues) == 0), issues


def check_operational_sanity(records):
    """券商运营指标合理性：funded accounts 应大体单调增；AUM/交易量为正。
    records: 已排序（时间升序）的运营记录（同 period_type）。返回 issues[]。"""
    issues = []
    prev_funded = None
    for r in records:
        f = r.get("funded_accounts")
        if f is not None:
            if f <= 0:
                issues.append(f"{r['period']} funded<=0")
            if prev_funded is not None and f < prev_funded * 0.85:
                issues.append(f"{r['period']} funded 环比骤降 {prev_funded}->{f}（疑似季度/年度错配）")
            prev_funded = f
        for k in ("client_assets_mn", "trading_volume_mn", "margin_balance_mn"):
            v = r.get(k)
            if v is not None and v < 0:
                issues.append(f"{r['period']} {k}<0")
    return issues


def cross_check_annual_vs_quarters(annual_rec, quarter_recs, key, tol=0.03):
    """全年 flow 指标 ≈ 四个季度之和（交易量等）。tol 容差。返回 (ok, msg)。"""
    qs = [q.get(key) for q in quarter_recs if q.get(key) is not None]
    a = annual_rec.get(key)
    if a is None or len(qs) < 4:
        return True, None
    s = sum(qs)
    d = pct_diff(s, a)
    if d is not None and d > tol:
        return False, f"{key}: 四季度和={s:.0f} vs 全年={a:.0f} (差{d*100:.1f}%)"
    return True, None


def assign_confidence(has_openapi, has_pdf, cross_ok):
    """
    verified:       OpenAPI 值；或 PDF 值与 OpenAPI 交叉一致
    single_source:  仅一个来源（如运营指标只有 PDF）
    conflict:       多源冲突
    """
    if has_openapi and has_pdf:
        return "verified" if cross_ok else "conflict"
    if has_openapi:
        return "verified"
    if has_pdf:
        return "single_source"
    return "missing"
