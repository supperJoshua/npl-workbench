"""单包处置简报生成（Markdown）。"""
from __future__ import annotations

import argparse
import os

import ledger
import recovery
import curve
import nodes

NEXT_ACTION = {
    "可诉": "30 天内完成诉前财产调查并立案，同步核查诉讼时效",
    "可执": "核对查封顺位与评估排期，推动进入拍卖；无财产的转终本并保留恢复执行",
    "可谈": "出分期或以物抵债方案，先算清过户税费与持有成本再谈折价",
    "可核销": "补齐损失认定材料，走核销议案；同步保留追索与恢复执行可能",
    "待定": "补录处置阶段信息，否则无法进入分层与资源排序",
}


def brief(path: str, nodes_path: str | None = None) -> str:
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

    lines += ["## 回收曲线（中性情景，等速假设）", "", "```", curve.ascii_chart(df), "```", ""]

    nd_path = nodes_path or "data/sample_nodes.csv"
    if os.path.exists(nd_path):
        nd = nodes.load(nd_path)
        cur = nodes.current(nd)
        stl = cur[cur["stalled"]]
        lines += ["## 节点健康度", "",
                  f"- 有节点记录的案件：**{len(cur)}**",
                  f"- 停滞超过 {nodes.STALL_DAYS} 天：**{len(stl)}**", ""]
        if len(stl):
            lines += ["| 案件 | 当前节点 | 停留天数 |", "|---|---|---|"]
            for _, r in stl.head(10).iterrows():
                lines.append(f"| {r['case_id']} | {r['current_node']} | {int(r['days_idle'])} |")
            lines.append("")

    lines += ["## 下一步动作", "", "| 分层 | 户数 | 建议动作 |", "|---|---|---|"]
    for layer, r in s.iterrows():
        lines.append(f"| {layer} | {int(r['户数'])} | {NEXT_ACTION.get(layer, '')} |")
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
    ap.add_argument("--nodes", default="data/sample_nodes.csv")
    args = ap.parse_args()
    print(brief(args.data, args.nodes))
