"""回收曲线：按季度累计回收（中性情景，等速假设）。"""
from __future__ import annotations

import pandas as pd


def quarterly(df: pd.DataFrame, factor: float = 1.0, max_q: int = 8) -> pd.DataFrame:
    """等速假设：回收在 exp_years 内平均发生。"""
    rows = []
    for q in range(1, max_q + 1):
        qy = q / 4
        cum = 0.0
        for _, r in df.iterrows():
            rate = min(r["base_recovery_rate"] * factor, 1.0)
            if r["exp_years"] <= 0:
                continue  # 已核销，不再产生回收
            done = min(qy / r["exp_years"], 1.0)
            cum += r["claim_amt"] * rate * done
        rows.append({"季度": f"Q{q}", "累计回收_万元": round(cum, 1)})
    return pd.DataFrame(rows)


def ascii_chart(df: pd.DataFrame, factor: float = 1.0, width: int = 36) -> str:
    """不依赖图表库的文本曲线，便于在任何终端与 issue 里贴出。"""
    c = quarterly(df, factor)
    vmax = c["累计回收_万元"].max() or 1
    lines = []
    for _, r in c.iterrows():
        n = int(r["累计回收_万元"] / vmax * width)
        lines.append(f"{r['季度']:>3} |{'█' * n}{'·' * (width - n)}| {r['累计回收_万元']:>9.1f}")
    return "\n".join(lines)
