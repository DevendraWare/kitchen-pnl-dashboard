import streamlit as st
import pandas as pd
import plotly.express as px

 

st.set_page_config(
    page_title="Kitchen PNL Dashboard",
    layout="wide"
)

st.title(" Kitchen PNL Dashboard")
st.caption("Business performance and variance analysis")




st.markdown("""
<style>

.main {
    background-color: #0f172a;
}

h1, h2, h3 {
    color: white;
}

[data-testid="metric-container"] {
    background: #1e293b;
    border-radius: 10px;
    padding: 14px;
    border: 1px solid #334155;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

</style>
""", unsafe_allow_html=True)



@st.cache_data
def load_data():
    return pd.read_csv("data/cleaned_kitchen_pnl.csv")


df = load_data()


# --- SIDEBAR FILTERS  

st.sidebar.header("Dashboard Filters")

selected_months = st.sidebar.multiselect(
    "Month",
    df["MONTH"].unique(),
    default=df["MONTH"].unique()
)

selected_cities = st.sidebar.multiselect(
    "City",
    df["CITY"].unique(),
    default=df["CITY"].unique()
)

selected_ebitda = st.sidebar.multiselect(
    "EBITDA Category",
    df["EBITDA_CATEGORY"].unique(),
    default=df["EBITDA_CATEGORY"].unique()
)

min_revenue = float(df["NET REVENUE"].min())
max_revenue = float(df["NET REVENUE"].max())

revenue_filter = st.sidebar.slider(
    "Revenue Range",
    min_revenue,
    max_revenue,
    (min_revenue, max_revenue)
)


#  APPLY FILTERS  

filtered_df = df[
    (df["MONTH"].isin(selected_months)) &
    (df["CITY"].isin(selected_cities)) &
    (df["EBITDA_CATEGORY"].isin(selected_ebitda)) &
    (df["NET REVENUE"].between(revenue_filter[0], revenue_filter[1]))
]


#  KPI SECTION  

total_revenue = filtered_df["NET REVENUE"].sum()
avg_gm = filtered_df["GM_PERCENT"].mean()
avg_ebitda = filtered_df["EBITDA_PERCENT"].mean()
store_count = filtered_df["STORE"].nunique()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("Total Revenue", f"₹ {total_revenue:,.0f}")
kpi2.metric("Average GM %", f"{avg_gm:.2f}%")
kpi3.metric("Average EBITDA %", f"{avg_ebitda:.2f}%")
kpi4.metric("Stores", store_count)

st.divider()


#  CHARTS  

city_revenue = (
    filtered_df.groupby("CITY")["NET REVENUE"]
    .sum()
    .reset_index()
)

city_chart = px.bar(
    city_revenue,
    x="CITY",
    y="NET REVENUE",
    title="Revenue by City"
)

store_ebitda = (
    filtered_df.groupby("STORE")["KITCHEN EBITDA"]
    .sum()
    .reset_index()
    .sort_values(by="KITCHEN EBITDA", ascending=False)
)

ebitda_chart = px.bar(
    store_ebitda.head(10),
    x="STORE",
    y="KITCHEN EBITDA",
    title="Top Stores by EBITDA"
)

monthly_revenue = (
    filtered_df.groupby("MONTH")["NET REVENUE"]
    .sum()
    .reset_index()
)

trend_chart = px.line(
    monthly_revenue,
    x="MONTH",
    y="NET REVENUE",
    markers=True,
    title="Monthly Revenue Trend"
)

scatter_chart = px.scatter(
    filtered_df,
    x="NET REVENUE",
    y="KITCHEN EBITDA",
    color="CITY",
    hover_data=["STORE"],
    title="Revenue vs EBITDA"
)


left_col, right_col = st.columns(2)

with left_col:
    st.plotly_chart(city_chart, use_container_width=True)

with right_col:
    st.plotly_chart(ebitda_chart, use_container_width=True)


bottom_left, bottom_right = st.columns(2)

with bottom_left:
    st.plotly_chart(trend_chart, use_container_width=True)

with bottom_right:
    st.plotly_chart(scatter_chart, use_container_width=True)


# ---------------- DATA TABLE ---------------- 
st.subheader("Filtered Dataset")
st.dataframe(filtered_df, use_container_width=True)



# ---------------- DOWNLOAD OPTION ---------------- 

csv_file = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download CSV",
    csv_file,
    "filtered_kitchen_data.csv",
    "text/csv"
)

# ---------------- VARIANCE ANALYSIS ---------------- #

st.divider()
st.header("Variance Analysis")

variance_by_cohort = (
    filtered_df.groupby("REVENUE COHORT")["VARIANCE"]
    .mean()
    .reset_index()
)

variance_chart = px.bar(
    variance_by_cohort,
    x="REVENUE COHORT",
    y="VARIANCE",
    text_auto=True,
    title="Average Variance by Revenue Cohort"
)

st.plotly_chart(variance_chart, use_container_width=True)


variance_distribution = (
    filtered_df.groupby("VARIANCE_BUCKET")["STORE"]
    .nunique()
    .reset_index()
)

distribution_chart = px.pie(
    variance_distribution,
    names="VARIANCE_BUCKET",
    values="STORE",
    title="Store Distribution by Variance Bucket"
)

st.plotly_chart(distribution_chart, use_container_width=True)


st.subheader("Revenue Cohort vs EBITDA Category")

heatmap_data = pd.pivot_table(
    filtered_df,
    values="STORE",
    index="REVENUE COHORT",
    columns="EBITDA_CATEGORY",
    aggfunc="count",
    fill_value=0
)

st.dataframe(heatmap_data, use_container_width=True)


monthly_variance = (
    filtered_df.groupby("MONTH")["VARIANCE"]
    .mean()
    .reset_index()
)

variance_trend_chart = px.line(
    monthly_variance,
    x="MONTH",
    y="VARIANCE",
    markers=True,
    title="Monthly Variance Trend"
)

st.plotly_chart(variance_trend_chart, use_container_width=True)


st.subheader("Top High Variance Stores")

top_variance_stores = (
    filtered_df.groupby("STORE")["VARIANCE"]
    .mean()
    .reset_index()
    .sort_values(by="VARIANCE", ascending=False)
    .head(10)
)

top_variance_chart = px.bar(
    top_variance_stores,
    x="STORE",
    y="VARIANCE",
    title="Highest Variance Stores"
)

st.plotly_chart(top_variance_chart, use_container_width=True)