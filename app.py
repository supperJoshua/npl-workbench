"""Streamlit 界面（可选）。运行：streamlit run app.py"""
import streamlit as st

import sys
sys.path.insert(0, "src")
import ledger
import recovery
import report

st.set_page_config(page_title="NPL Workbench", layout="wide")
st.title("NPL Workbench · 处置台账与回收测算")
st.caption("演示数据为合成数据，不含任何真实信息")

path = st.sidebar.text_input("台账路径", "data/sample_portfolio.csv")
df = ledger.load(path)

c1, c2, c3, c4 = st.columns(4)
c1.metric("户数", len(df))
c2.metric("债权总额(万元)", f"{df['claim_amt'].sum():.0f}")
c3.metric("账面成本(万元)", f"{df['cost_basis'].sum():.0f}")
c4.metric("平均账龄(年)", f"{df['months_elapsed'].mean()/12:.1f}")

st.subheader("分层结构")
st.dataframe(ledger.summary(df), use_container_width=True)

st.subheader("三情景回收测算")
st.dataframe(recovery.scenario_table(df), use_container_width=True)

st.subheader("敏感性")
st.dataframe(recovery.sensitivity(df), use_container_width=True)

st.subheader("单包简报")
st.markdown(report.brief(path))
