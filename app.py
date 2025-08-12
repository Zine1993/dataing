import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="活跃用户预测模型", layout="wide")

st.title("📈 活跃用户预测模型")
st.write("输入当前活跃、每天新增、留存曲线，预测未来 N 天的活跃用户。")

# 输入参数
current_active = st.number_input("当前活跃用户数", value=5000, min_value=0)
days = st.number_input("预测天数", value=7, min_value=1, max_value=60)

# 每天新增
default_new = [1000 for _ in range(days)]
daily_new_str = st.text_input("每天新增用户（用逗号分隔）", 
                              value=",".join(map(str, default_new)))
daily_new = [int(x.strip()) for x in daily_new_str.split(",") if x.strip().isdigit()]

# 留存率曲线
default_ret = [1.0, 0.4, 0.3, 0.25, 0.22, 0.20, 0.19, 0.18]
retention_str = st.text_input("留存率曲线 D0,D1,D2...（0-1之间）", 
                              value=",".join(map(str, default_ret)))
retention_curve = [float(x.strip()) for x in retention_str.split(",") if x.strip()]

# 模型计算
cohorts = np.zeros((len(daily_new)+1, len(daily_new)+1))
cohorts[0, 0] = current_active

for i in range(len(daily_new)+1):
    if i == 0:
        base = current_active
    else:
        base = daily_new[i-1]
    for j in range(i, len(daily_new)+1):
        day_offset = j - i
        if day_offset < len(retention_curve):
            cohorts[i, j] = base * retention_curve[day_offset]

active_forecast = cohorts.sum(axis=0)

# 输出表格
df = pd.DataFrame({
    "Day": list(range(len(active_forecast))),
    "预测活跃用户": active_forecast.astype(int)
})

st.subheader("预测结果")
st.line_chart(df.set_index("Day"))
st.dataframe(df, use_container_width=True)
st.caption("提示：调整每日新增和留存曲线即可实时看到预测变化。")
