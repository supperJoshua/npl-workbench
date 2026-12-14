"""单包处置简报生成（Markdown）。"""
from __future__ import annotations

import argparse

import ledger
import recovery


def brief(path: str) -> str:
    df = ledger.load(path)
    issues = ledger.check(df)

    lines = ["# 资产包处置简报（合成数据演示）", ""]
    lines.append(f"- 户数：**{len(df)}**")
    lines.append(f"- 债权总额：**{df['claim_amt'].sum():.0f} 万元**")
    lines.append(f"- 账面成本：**{df['cost_basis'].sum():.0f} 万元**")
    lines.append(f"- 平均账龄：{df['months_elapsed'].mean() / 12:.1f} 年")
    lines.append("")

    lines += ["## 分层结构", "", "| 分层 | 户数 | 债权额(万元) | 成本(万元) | 加权回收率 |",
              "|---|---|---|---|---|"]
    s = ledger.summary(df)
    for layer, r in s.iterrows():
        lines.append(
            f"| {layer} | {int(r['户数'])} | {r['债权额_万元']:.0f} | "
            f"{r['成本_万元']:.0f} | {r['加权回收率']:.1%} |"
        )
    lines.append("")

    lines += ["## 三情景回收测算", "",
              "| 情景 | 回收额(万元) | 回收现值(万元) | 综合回收率 | 对成本覆盖率 |",
              "|---|---|---|---|---|"]
    st = recovery.scenario_table(df)
    for _, r in st.iterrows():
        lines.append(
            f"| {r['情景']} | {r['回收额_万元']} | {r['回收现值_万元']} | "
            f"{r['综合回收率']:.1%} | {r['对成本覆盖率']:.2f}x |"
        )
    lines.append("")

    lines += ["## 敏感性（现值，万元）", "",
              "| 回收年限 | " + " | ".join(f"{int(x*100)}%" for x in [0.3, 0.4, 0.5, 0.6, 0.7]) + " |",
              "|---|" + "---|" * 5]
    se = recovery.sensitivity(df)
    for _, r in se.iterrows():
        vals = " | ".join(str(r[c]) for c in se.columns if c != "回收年限")
        lines.append(f"| {int(r['回收年限'])} | {vals} |")
    lines.append("")

    if issues:
        lines += ["## 数据质量问题", ""] + [f"- {i}" for i in issues] + [""]
    else:
        lines += ["## 数据质量", "", "- 字段校验通过", ""]

    lines += ["## 结论", "",
              "回收区间以中性情景为基准，悲观情景用于压力测试；"
              "对成本覆盖率低于 1.0x 的包，需在下一次报价中下调出价或提高处置优先级。", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/sample_portfolio.csv")
    args = ap.parse_args()
    print(brief(args.data))
