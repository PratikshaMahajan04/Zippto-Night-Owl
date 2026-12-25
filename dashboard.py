import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Night Owl Delivery Performance Dashboard")

st.markdown("---")

# Key Performance Indicators
col1, col2, col3, col4 = st.columns(4)

col1.metric("Delivered Orders", "316,981")
col2.metric("Night Orders", "29,343")
col3.metric("Night Order Share", "16.89%")
col4.metric("Night Repeat Rate", "85.72%")

st.markdown("---")

st.header("📊 City-wise Net GMV")

city_data = pd.DataFrame({
    "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    "Net GMV": [32119419.37, 29158100.17, 17013932.30, 16813464.75]
})

st.bar_chart(city_data.set_index("City"))

st.header("🌞 Day vs 🌙 Night AOV")

aov_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "AOV": [575.30, 475.08]
})

st.bar_chart(aov_data.set_index("Period"))

st.header("💰 Contribution Margin per Order")

cm_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Contribution": [97.17, -21.52]
})

st.bar_chart(cm_data.set_index("Period"))

st.header("🚴 Delivery Performance")

delivery_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "On-Time Delivery (%)": [66.58, 80.31]
})

st.bar_chart(delivery_data.set_index("Period"))

st.header("🎯 Free Delivery Experiment")

st.write("Free Delivery Night Orders per User: **0.7467**")
st.write("Control Night Orders per User: **0.6501**")
st.metric("Percentage Lift", "14.85%")

st.markdown("---")
st.caption("Zippto Night Owl | Data Analysis Project")