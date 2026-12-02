import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO

# -------------------------- 页面基础配置 --------------------------
st.set_page_config(
    page_title="企业信贷审计风险评估平台",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化会话存储
if "history" not in st.session_state:
    st.session_state["history"] = []

# 行业参考标准（商贸批发）
INDUSTRY_STD = {
    "资产负债率上限": 0.70,
    "销售净利率下限": 0.03,
    "流动比率下限": 1.2,
    "应收营收占比上限": 0.30
}

# -------------------------- 侧边栏导航 --------------------------
with st.sidebar:
    st.title("📋 功能导航")
    page = st.radio(
        "选择页面",
        ["企业风险评估", "多年指标对比", "指标说明文档", "评估历史记录"]
    )
    st.divider()
    st.info("适用：商贸批发企业信贷审计打分")

# -------------------------- 页面1：风险评估 --------------------------
if page == "企业风险评估":
    st.title("🏦 企业信贷审计风险评估平台")
    st.subheader("财务指标录入 + 自动风险打分 & 可视化")
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        firm_name = st.text_input("企业名称", value="恒信商贸有限公司")
        industry = st.selectbox("所属行业", ["商贸批发", "制造业", "服务业"])
        credit_limit = st.number_input("申请授信额度（万元）", min_value=0, value=300)
    with col2:
        revenue = st.number_input("营业收入（万元）", min_value=0, value=860)
        net_profit = st.number_input("净利润（万元）", value=72)
        total_asset = st.number_input("资产总额（万元）", min_value=0, value=1200)
        total_liability = st.number_input("负债总额（万元）", min_value=0, value=680)
    with col3:
        current_asset = st.number_input("流动资产（万元）", min_value=0, value=520)
        current_liability = st.number_input("流动负债（万元）", min_value=0, value=400)
        receivable = st.number_input("应收账款（万元）", min_value=0, value=210)
        cash_flow = st.number_input("经营现金流净额（万元）", value=45)

    st.subheader("情景与附加疑点")
    scenario = st.radio("评估情景", ["基准（正常市场）", "下行压力情景", "极端压力情景"])
    extra_flag = st.multiselect(
        "手动补充审计疑点",
        ["应收账款激增", "连续亏损", "对外担保金额大", "客户集中度高", "无"]
    )

    submit = st.button("✅ 开始风险评估", type="primary")

    if submit:
        # 指标计算
        debt_ratio = total_liability / total_asset if total_asset > 0 else np.nan
        net_margin = net_profit / revenue if revenue > 0 else np.nan
        current_ratio = current_asset / current_liability if current_liability > 0 else np.nan
        receivable_ratio = receivable / revenue if revenue > 0 else np.nan

        score = 100
        warn_list = []
        advice_list = []
        risk_mitigate_list = []

        if debt_ratio > INDUSTRY_STD["资产负债率上限"]:
            score -= 20
            warn_list.append(f"⚠️ 资产负债率 {debt_ratio:.2%}，高于行业警戒值")
            advice_list.append("建议：控制新增负债，优化债务结构，优先偿还高息负债。")
            risk_mitigate_list.append("风险规避：要求企业补充不动产、存货等抵质押物，降低敞口。")
        if net_margin < INDUSTRY_STD["销售净利率下限"]:
            score -= 15
            warn_list.append(f"⚠️ 销售净利率 {net_margin:.2%}，盈利偏弱")
            advice_list.append("建议：核查成本管控，优化毛利低的业务板块，评估定价策略。")
            risk_mitigate_list.append("风险规避：设置盈利指标触发条款，利润持续下滑时提前收回部分授信。")
        if current_ratio < INDUSTRY_STD["流动比率下限"]:
            score -= 15
            warn_list.append(f"⚠️ 流动比率 {current_ratio:.2f}，短期偿债偏弱")
            advice_list.append("建议：预留流动资金，缩短账期，避免短期集中兑付压力。")
            risk_mitigate_list.append("风险规避：采用分期放款，不要一次性投放全部额度，跟踪现金流回款。")
        if receivable_ratio > INDUSTRY_STD["应收营收占比上限"]:
            score -= 10
            warn_list.append(f"⚠️ 应收占营收 {receivable_ratio:.2%}，占比偏高")
            advice_list.append("建议：加强应收账款催收，评估客户信用，计提坏账准备。")
            risk_mitigate_list.append("风险规避：可做应收账款保理，转移回款风险，定期函证大额客户。")
        if net_profit < 0:
            score -= 20
            warn_list.append("🔴 企业净利润为负，存在亏损风险")
            advice_list.append("建议：审慎授信，核查亏损原因，要求提供补增担保或还款来源证明。")
            risk_mitigate_list.append("风险规避：暂缓大额授信，优先采用担保类产品，密切跟踪月度经营报表。")
        if "连续亏损" in extra_flag:
            score -= 15
            warn_list.append("🔴 标记：连续亏损疑点")
            advice_list.append("建议：持续跟踪经营改善情况，设置分期还款、缩减授信额度。")
            risk_mitigate_list.append("风险规避：设置预警线，连续亏损超过两期直接启动压缩授信流程。")
        if "应收账款激增" in extra_flag:
            score -= 10
            warn_list.append("🔴 标记：应收账款激增疑点")
            advice_list.append("建议：对应收账款函证，核实交易真实性，防范虚增收入。")
            risk_mitigate_list.append("风险规避：核查上下游合同、物流单据，防止虚构销售虚增资产。")

        score = max(score, 0)

        # 风险等级
        if score >= 80:
            level = "低风险 ✅"
            color = "green"
            advice_list.insert(0, "综合结论：企业整体风险可控，可按流程正常审批授信，持续常规监测。")
        elif score >= 60:
            level = "关注类 ⚠️"
            color = "orange"
            advice_list.insert(0, "综合结论：存在部分薄弱指标，授信可以审批，但增加定期财务复核。")
        elif score >= 40:
            level = "较高风险 🟠"
            color = "#ff7800"
            advice_list.insert(0, "综合结论：风险偏高，建议降低授信金额，追加抵质押或第三方担保。")
        else:
            level = "高风险 🔴"
            color = "red"
            advice_list.insert(0, "综合结论：风险较高，建议审慎否决本次授信，或等待经营明显改善后再评估。")

        # 保存记录
        record = {
            "企业名称": firm_name,
            "行业": industry,
            "授信申请": credit_limit,
            "综合得分": score,
            "风险等级": level,
            "资产负债率": debt_ratio,
            "净利率": net_margin,
            "流动比率": current_ratio,
            "应收占营收": receivable_ratio,
            "情景": scenario
        }
        st.session_state["history"].append(record)

        st.divider()
        st.subheader("📌 评估结果")
        st.metric(label="综合风险得分", value=f"{score:.1f} / 100")
        st.markdown(f"<h3 style='color:{color}'>风险等级：{level}</h3>", unsafe_allow_html=True)

        if warn_list:
            for w in warn_list:
                st.warning(w)
        else:
            st.success("✅ 财务指标整体符合商贸行业常规标准，无自动识别重大预警")

        # 审计 & 授信建议
        st.subheader("📋 审计 & 授信建议")
        for a in advice_list:
            st.info(a)

        # 新增：风险规避缓释方案（较高/高风险才重点展示）
        if score < 70 and len(risk_mitigate_list) > 0:
            st.subheader("🛡️ 风险规避与缓释措施")
            for m in risk_mitigate_list:
                st.error(m)

        # 指标表格
        st.subheader("📑 财务指标汇总")
        df_index = pd.DataFrame({
            "指标": ["资产负债率", "销售净利率", "流动比率", "应收占营收比重"],
            "计算值": [f"{debt_ratio:.2%}", f"{net_margin:.2%}", f"{current_ratio:.2f}", f"{receivable_ratio:.2%}"]
        })
        st.dataframe(df_index, use_container_width=True)

        # 图表：资产负债柱状图
        fig_bar = px.bar(
            x=["资产总额", "负债总额"],
            y=[total_asset, total_liability],
            title="资产 vs 负债（单位：万元）",
            color=["资产总额", "负债总额"],
            text_auto=True
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # 雷达图
        radar_data = pd.DataFrame({
            "维度": ["偿债能力", "盈利能力", "营运能力", "现金流质量"],
            "分值": [
                max(0, 100 - debt_ratio * 100),
                max(0, min(100, net_margin * 100 * 3)),
                max(0, 100 - receivable_ratio * 100),
                max(0, min(100, cash_flow / revenue * 200 if revenue else 50))
            ]
        })
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=radar_data["分值"],
            theta=radar_data["维度"],
            fill="toself",
            name="企业得分"
        ))
        fig_radar.update_layout(polar=dict(radialaxis=dict(range=[0, 100])), title="风险维度雷达图")
        st.plotly_chart(fig_radar, use_container_width=True)

        # 导出报告
        output = StringIO()
        pd.DataFrame([record]).to_csv(output, index=False, encoding="utf-8-sig")
        st.download_button(
            label="📥 导出本次评估报告 CSV",
            data=output.getvalue(),
            file_name=f"{firm_name}_风险评估报告.csv",
            mime="text/csv"
        )

# -------------------------- 页面2：多年指标对比 --------------------------
elif page == "多年指标对比":
    st.title("📈 多年财务指标趋势对比")
    st.divider()
    st.write("录入连续三年财务数据，自动生成趋势折线图，判断企业经营变化")

    col_y1, col_y2, col_y3 = st.columns(3)
    with col_y1:
        y1 = st.text_input("年份1", value="2023")
        rev1 = st.number_input(f"{y1} 营业收入", value=720)
        np1 = st.number_input(f"{y1} 净利润", value=45)
        ast1 = st.number_input(f"{y1} 总资产", value=950)
        lia1 = st.number_input(f"{y1} 总负债", value=550)
    with col_y2:
        y2 = st.text_input("年份2", value="2024")
        rev2 = st.number_input(f"{y2} 营业收入", value=790)
        np2 = st.number_input(f"{y2} 净利润", value=58)
        ast2 = st.number_input(f"{y2} 总资产", value=1080)
        lia2 = st.number_input(f"{y2} 总负债", value=620)
    with col_y3:
        y3 = st.text_input("年份3", value="2025")
        rev3 = st.number_input(f"{y3} 营业收入", value=860)
        np3 = st.number_input(f"{y3} 净利润", value=72)
        ast3 = st.number_input(f"{y3} 总资产", value=1200)
        lia3 = st.number_input(f"{y3} 总负债", value=680)

    trend_df = pd.DataFrame({
        "年份": [y1, y2, y3],
        "营业收入": [rev1, rev2, rev3],
        "净利润": [np1, np2, np3],
        "资产总额": [ast1, ast2, ast3],
        "负债总额": [lia1, lia2, lia3]
    })
    st.dataframe(trend_df, use_container_width=True)

    fig_line = px.line(trend_df, x="年份", y=["营业收入", "净利润"], markers=True, title="营收与净利润趋势")
    st.plotly_chart(fig_line, use_container_width=True)

    fig_line2 = px.line(trend_df, x="年份", y=["资产总额", "负债总额"], markers=True, title="资产负债规模趋势")
    st.plotly_chart(fig_line2, use_container_width=True)

# -------------------------- 页面3：指标说明 --------------------------
elif page == "指标说明文档":
    st.title("📖 指标说明与行业参考（商贸批发）")
    st.divider()
    explain = pd.DataFrame({
        "指标": [
            "资产负债率",
            "销售净利率",
            "流动比率",
            "应收账款占营收比重"
        ],
        "含义": [
            "负债/总资产，衡量长期偿债压力",
            "净利润/营业收入，盈利水平",
            "流动资产/流动负债，短期偿债能力",
            "应收款占销售收入比例，回款风险"
        ],
        "商贸参考安全线": [
            "≤70%",
            "≥3%",
            "≥1.2",
            "≤30%"
        ]
    })
    st.dataframe(explain, use_container_width=True)
    st.info("打分逻辑：指标越偏离安全标准，扣分值越高，最后汇总得到 0–100 风险分数。")

# -------------------------- 页面4：评估历史 --------------------------
elif page == "评估历史记录":
    st.title("📜 历史评估记录")
    st.divider()
    if len(st.session_state["history"]) == 0:
        st.info("还没有评估记录，回到风险评估页面提交第一份！")
    else:
        hist_df = pd.DataFrame(st.session_state["history"])
        st.dataframe(hist_df, use_container_width=True)
        if st.button("清空历史记录"):
            st.session_state["history"] = []
            st.rerun()
