"""台账加载、字段校验与分层统计。"""
from __future__ import annotations

import pandas as pd

REQUIRED = [
    "case_id", "region", "collateral", "claim_amt", "cost_basis",
    "stage", "months_elapsed", "exp_years", "base_recovery_rate",
]

STAGES = ["可诉", "可执", "可谈", "可核销"]

# 处置阶段 -> 分层（口径见 docs/design.md）
STAGE_MAP = {
    "未诉": "可诉",
    "已诉未执": "可执",
    "执行中": "可执",
    "谈判中": "可谈",
    "已核销": "可核销",
}


def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"缺少字段: {missing}")
    df["layer"] = df["stage"].map(STAGE_MAP).fillna("待定")
    return df


def check(df: pd.DataFrame) -> list[str]:
    """返回数据质量问题清单，空列表代表通过。"""
    issues: list[str] = []
    if df["case_id"].duplicated().any():
        dup = df.loc[df["case_id"].duplicated(), "case_id"].tolist()
        issues.append(f"case_id 重复: {dup}")
    if (df["claim_amt"] <= 0).any():
        issues.append("存在 claim_amt <= 0 的记录")
    if df["base_recovery_rate"].isna().any():
        issues.append("存在 base_recovery_rate 缺失的记录")
    bad_stage = df.loc[~df["stage"].isin(STAGE_MAP), "stage"].unique().tolist()
    if bad_stage:
        issues.append(f"未映射的 stage: {bad_stage}")
    return issues


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """按分层统计户数、债权额、成本，并给出加权回收率。"""
    df = df.copy()
    df["weighted"] = df["claim_amt"] * df["base_recovery_rate"]
    g = df.groupby("layer").agg(
        户数=("case_id", "count"),
        债权额_万元=("claim_amt", "sum"),
        成本_万元=("cost_basis", "sum"),
        加权回收额_万元=("weighted", "sum"),
    )
    g["加权回收率"] = (g["加权回收额_万元"] / g["债权额_万元"]).round(3)
    return g.reindex([*STAGES, "待定"]).dropna(how="all")
