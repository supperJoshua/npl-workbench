"""案件节点跟踪：识别停滞案件与超期节点。"""
from __future__ import annotations

import pandas as pd

NODES = ["立案", "开庭", "调解", "执行立案", "评估", "拍卖", "回款"]
STALL_DAYS = 90  # 同一节点停留超过 90 天视为停滞


def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"])
    bad = df.loc[~df["node"].isin(NODES), "node"].unique().tolist()
    if bad:
        raise ValueError(f"未定义的节点: {bad}")
    return df


def current(df: pd.DataFrame, as_of: str | pd.Timestamp | None = None) -> pd.DataFrame:
    """取每个案件的最新节点，计算停留天数。"""
    as_of = pd.Timestamp(as_of) if as_of is not None else df["date"].max()
    last = (
        df.sort_values("date")
        .groupby("case_id", as_index=False)
        .tail(1)[["case_id", "node", "date"]]
        .rename(columns={"node": "current_node", "date": "last_date"})
    )
    last["days_idle"] = (as_of - last["last_date"]).dt.days
    last["stalled"] = last["days_idle"] > STALL_DAYS
    return last.sort_values("days_idle", ascending=False).reset_index(drop=True)


def stalled(df: pd.DataFrame, as_of=None) -> pd.DataFrame:
    cur = current(df, as_of)
    return cur[cur["stalled"]]


def progress(df: pd.DataFrame) -> pd.DataFrame:
    """每个节点上有多少案件，以及节点覆盖情况。"""
    cnt = df.groupby("node")["case_id"].nunique()
    out = pd.DataFrame({"案件数": cnt.reindex(NODES).fillna(0).astype(int)})
    out["占总案件"] = (out["案件数"] / df["case_id"].nunique()).round(3)
    return out
