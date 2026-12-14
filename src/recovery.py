"""三情景回收测算：显式参数、可复算。"""
from __future__ import annotations

import pandas as pd

# 情景系数：对基准回收率的乘数（方法假设，非任何机构口径）
SCENARIOS = {"乐观": 1.15, "中性": 1.00, "悲观": 0.80}
DISCOUNT_RATE = 0.08  # 年折现率，公开可讨论的假设值


def npv(amount_wan: float, years: float, rate: float = DISCOUNT_RATE) -> float:
    if years <= 0:
        return amount_wan
    return amount_wan / ((1 + rate) ** years)


def scenario_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, k in SCENARIOS.items():
        rate = (df["base_recovery_rate"] * k).clip(upper=1.0)
        nom = (df["claim_amt"] * rate).sum()
        pv = sum(
            npv(a, y) for a, y in zip(df["claim_amt"] * rate, df["exp_years"])
        )
        rows.append({
            "情景": name,
            "系数": k,
            "回收额_万元": round(nom, 1),
            "回收现值_万元": round(pv, 1),
            "综合回收率": round(float(rate.mean()), 3),
            "对成本覆盖率": round(float(nom / df["cost_basis"].sum()), 2),
        })
    return pd.DataFrame(rows)


def sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    """回收率 × 回收年限 的敏感性网格（现值，万元）。"""
    rates = [0.3, 0.4, 0.5, 0.6, 0.7]
    years = [1, 2, 3, 5]
    grid = []
    for y in years:
        row = {"回收年限": y}
        for r in rates:
            row[f"{int(r * 100)}%"] = round(npv(df["claim_amt"].sum() * r, y), 1)
        grid.append(row)
    return pd.DataFrame(grid)
