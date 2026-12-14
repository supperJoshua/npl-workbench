# NPL Workbench · 不良资产处置台账与回收测算工具

> 一个给一线处置人员用的小工具：把资产包台账的字段口径统一，把回收测算做成可复算的三情景模型，把每笔案件的节点盯住，一键生成单包简报。
>
> A small, opinionated toolkit for NPL (non-performing loan) disposal teams: one ledger schema, a three-scenario recovery model, case-node tracking, and a one-click portfolio brief.

![status](https://img.shields.io/badge/status-v0.2-blue)
![license](https://img.shields.io/badge/license-MIT-blue)
![data](https://img.shields.io/badge/data-100%25%20synthetic-lightgrey)

---

## 为什么做这个 / Why

一线处置最耗时的不是谈判，是**对不齐口径**：台账在 Excel 里各写各的，回收测算每次重算，案件停在哪个节点没人知道，人一走经验就散。这个项目只解决四件事：

1. **一套字段口径**：户 → 抵押物 → 案件 → 回款，四层结构，字段含义写死在 `docs/design.md`。
2. **一个可复算的测算**：三情景（乐观 / 中性 / 悲观）+ 折现，参数全部显式，任何人可以复现你的数字。
3. **一条叠在时间轴上的节点**：立案 → 开庭 → 调解 → 执行立案 → 评估 → 拍卖 → 回款，超过 90 天未动就标记为停滞。
4. **一份能直接发出去的简报**：分层、回收区间、节点健康度、下一步动作，Markdown 输出。

## 快速开始 / Quick Start

```bash
pip install -r requirements.txt
python src/report.py --data data/sample_portfolio.csv --nodes data/sample_nodes.csv
```

输出一张分层统计表 + 三情景回收测算 + 回收曲线 + 节点健康度 + 下一步动作。全部基于 `data/` 里的**合成数据**。

可选界面：

```bash
streamlit run app.py
```

## 目录结构 / Structure

```
src/ledger.py      台账加载、字段校验、四类分层（可诉/可执/可谈/可核销）
src/recovery.py    三情景回收测算与折现
src/nodes.py       案件节点跟踪、停滞识别
src/curve.py       季度回收曲线（文本图表，不依赖图表库）
src/report.py      单包简报（Markdown）
app.py             Streamlit 界面（可选）
data/              合成数据（不含任何真实信息）
docs/design.md     字段口径与测算假设说明
ROADMAP.md         版本计划
```

## 演示输出 / Sample Output

20 户合成包：债权 2.46 亿、成本 1.23 亿，中性情景回收 43.6%、对成本覆盖 0.78x，悲观情景 34.9%。

| 情景 | 回收额(万元) | 回收现值(万元) | 综合回收率 | 对成本覆盖率 |
|---|---|---|---|---|
| 乐观 | 10992.4 | 9146.9 | 50.1% | 0.90x |
| 中性 | 9558.6 | 7953.8 | 43.6% | 0.78x |
| 悲观 | 7646.9 | 6363.1 | 34.9% | 0.62x |

节点健康度：20 户有记录，3 户停滞超过 90 天（均停在“开庭”），简报直接列案件清单。

## 数据与合规 / Data & Compliance

**本仓库只使用合成数据。** 不含任何真实债务人姓名、身份证号、联系方式、抵押物地址、案件编号，也不含任何机构的内部制度、模板与台账。

- 所有 `case_id`、`region`、金额、日期均为构造值。
- 测算参数（折现率、情景系数、停滞阈值）是公开可讨论的方法假设，不是任何机构的真实口径。
- 如果你要接入真实数据，请自行在**私有仓库**中处理，并遵守所在机构的保密与合规要求。

## 路线图 / Roadmap

见 [ROADMAP.md](ROADMAP.md)。v0.1 完成台账与测算；v0.2 新增节点跟踪与回收曲线；v0.3 计划加入批转包分层定价模板与敏感性网格可视化。

## 许可 / License

MIT，见 [LICENSE](LICENSE)。欢迎 issue 与 PR，尤其是**字段口径**上的不同意见——这个领域最缺的就是口径共识。

## 免责 / Disclaimer

本项目是个人在公开知识基础上编写的工具，不构成任何投资、估值或法律意见；不隶属于任何机构，也不代表任何机构的立场与口径。
