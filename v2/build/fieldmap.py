#!/usr/bin/env python3
"""OpenAPI 财报 field_id -> 规范化 key 映射。

两个字段族：
  8xxx = 标准工商企业（FUTU / TIGR / IBKR / HOOD）
  9xxx = 银行族（SCHW）——利润表结构不同，无"毛利/营业总成本"概念
金额单位：OpenAPI 返回原始货币的"元"（HKD 或 USD），build.py 再统一换算。
"""

# 标准工商族利润表
INCOME_8XXX = {
    "8002": "revenue",          # 营业总收入
    "8003": "total_cost",       # 营业总成本 (COGS: 券商=佣金/利息/清算等直接成本)
    "8004": "gross_profit",     # 毛利
    "8005": "opex",             # 营业费用 (S&M+G&A+R&D)
    "8008": "selling",          # -销售费用
    "8009": "admin",            # -管理费用
    "8010": "rd",               # 研发费用
    "8017": "operating_income", # 营业利润
    "8034": "pretax_income",    # 税前利润
    "8035": "income_tax",       # 所得税
    "8037": "net_income",       # 净利润
    "8043": "net_income_parent",# 归母净利润
    "8047": "eps_basic",
    "8048": "eps_diluted",
}

# 银行族利润表 (SCHW)
INCOME_9XXX = {
    "9002": "revenue",           # 营业总收入 (净营收)
    "9003": "net_interest_income",
    "9006": "noninterest_income",
    "9016": "noninterest_expense",  # 非利息费用总计 (近似 opex)
    "9037": "pretax_income",
    "9038": "income_tax",
    "9040": "net_income",
    "9046": "net_income_parent",
    "9050": "eps_basic",
    "9051": "eps_diluted",
}

# 资产负债表（8xxx；银行族 9xxx 结构接近，用同名 fallback）
BALANCE = {
    "8001": "total_assets",       # 资产合计
    "8048": "total_liabilities",  # 负债合计
    "8081": "total_equity",       # 股东权益合计
    "8085": "equity_parent",      # 归母权益
    "8004": "cash",               # 现金和现金等价物
}
BALANCE_9XXX = {
    "9001": "total_assets",
    "9__L": "total_liabilities",  # 占位（银行表字段另处理，v1 先不强取）
}

# 现金流量表
CASHFLOW = {
    "8015": "operating_cf",  # 经营活动现金流量净额
    "8042": "investing_cf",
    "8056": "financing_cf",
    "8072": "free_cf",
    "8059": "common_stock_net",  # 普通股发行/回购净额（负=净回购）
}


def income_map(ticker):
    return INCOME_9XXX if ticker == "US.SCHW" else INCOME_8XXX


def balance_map(ticker):
    return BALANCE  # 8xxx 命名在多数标的通用；银行差异 v1 容忍缺失


def cashflow_map(ticker):
    return CASHFLOW
