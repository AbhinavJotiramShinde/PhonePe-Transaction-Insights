import os
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="PhonePe Pulse Dashboard", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(BASE_DIR, "output_csv")

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    data = {
        "aggregated_transaction": pd.read_csv(os.path.join(CSV_DIR, "aggregated_transaction.csv")),
        "aggregated_user": pd.read_csv(os.path.join(CSV_DIR, "aggregated_user.csv")),
        "aggregated_insurance": pd.read_csv(os.path.join(CSV_DIR, "aggregated_insurance.csv")),
        "map_transaction_hover": pd.read_csv(os.path.join(CSV_DIR, "map_transaction_hover.csv")),
        "map_insurance_hover": pd.read_csv(os.path.join(CSV_DIR, "map_insurance_hover.csv")),
        "map_user_hover": pd.read_csv(os.path.join(CSV_DIR, "map_user_hover.csv")),
        "top_transaction": pd.read_csv(os.path.join(CSV_DIR, "top_transaction.csv")),
        "top_insurance": pd.read_csv(os.path.join(CSV_DIR, "top_insurance.csv")),
        "top_user": pd.read_csv(os.path.join(CSV_DIR, "top_user.csv")),
    }
    return data

data = load_data()

agg_tx = data["aggregated_transaction"]
agg_user = data["aggregated_user"]
agg_ins = data["aggregated_insurance"]
top_tx = data["top_transaction"]
top_user = data["top_user"]
top_ins = data["top_insurance"]

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🔍 Filter Data")

years = sorted(agg_tx["year"].dropna().unique().tolist())
quarters = sorted(agg_tx["quarter"].dropna().unique().tolist())
states = sorted(agg_tx["state"].dropna().unique().tolist())

selected_year = st.sidebar.selectbox("Select Year", years, index=len(years) - 1)
selected_quarter = st.sidebar.selectbox("Select Quarter", quarters, index=0)
selected_state = st.sidebar.selectbox("Select State", states, index=0)

# -----------------------------
# Filtered Data
# -----------------------------
tx_filtered = agg_tx[
    (agg_tx["year"] == selected_year) &
    (agg_tx["quarter"] == selected_quarter) &
    (agg_tx["state"] == selected_state)
]

user_filtered = agg_user[
    (agg_user["year"] == selected_year) &
    (agg_user["quarter"] == selected_quarter) &
    (agg_user["state"] == selected_state)
]

ins_filtered = agg_ins[
    (agg_ins["year"] == selected_year) &
    (agg_ins["quarter"] == selected_quarter) &
    (agg_ins["state"] == selected_state)
]

top_tx_filtered = top_tx[
    (top_tx["year"] == selected_year) &
    (top_tx["quarter"] == selected_quarter)
]

top_user_filtered = top_user[
    (top_user["year"] == selected_year) &
    (top_user["quarter"] == selected_quarter)
]

top_ins_filtered = top_ins[
    (top_ins["year"] == selected_year) &
    (top_ins["quarter"] == selected_quarter)
]

# -----------------------------
# Title
# -----------------------------
st.title("PhonePe Pulse Data Visualization Dashboard")
st.write("Explore transaction, user, and insurance data across India.")

# -----------------------------
# KPI Cards
# -----------------------------
total_txn_count = tx_filtered["transaction_count"].sum()
total_txn_amount = tx_filtered["transaction_amount"].sum()
total_registered_users = user_filtered["registered_users"].max() if not user_filtered.empty else 0
total_insurance_amount = ins_filtered["insurance_amount"].sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Transaction Count", f"{total_txn_count:,.0f}")
c2.metric("Total Transaction Amount", f"₹ {total_txn_amount:,.2f}")
c3.metric("Registered Users", f"{total_registered_users:,.0f}")
c4.metric("Insurance Amount", f"₹ {total_insurance_amount:,.2f}")

st.markdown("---")

# -----------------------------
# 1. Transaction Value by Category
# -----------------------------
st.subheader(f"📊 Transaction Performance in {selected_state.title()} (Q{selected_quarter}, {selected_year})")

tx_by_category = (
    tx_filtered.groupby("transaction_name", as_index=False)
    .agg({
        "transaction_amount": "sum",
        "transaction_count": "sum"
    })
)

col1, col2 = st.columns(2)

with col1:
    fig_bar_tx = px.bar(
        tx_by_category,
        x="transaction_name",
        y="transaction_amount",
        color="transaction_name",
        title="Total Transaction Value by Category",
        labels={
            "transaction_name": "Category",
            "transaction_amount": "Amount"
        }
    )
    fig_bar_tx.update_layout(xaxis_tickangle=-25, showlegend=False)
    st.plotly_chart(fig_bar_tx, use_container_width=True)

with col2:
    fig_pie_tx = px.pie(
        tx_by_category,
        names="transaction_name",
        values="transaction_count",
        hole=0.4,
        title="Transaction Volume Share"
    )
    st.plotly_chart(fig_pie_tx, use_container_width=True)

st.markdown("---")

# -----------------------------
# 2. User Device Preferences
# -----------------------------
st.subheader(f"📱 User Device Preferences in {selected_state.title()} ({selected_year})")

device_pref = (
    user_filtered.dropna(subset=["brand", "brand_count"])
    .groupby("brand", as_index=False)["brand_count"]
    .sum()
    .sort_values(by="brand_count", ascending=False)
)

col3, col4 = st.columns(2)

if device_pref.empty:
    fallback_user = agg_user[
        (agg_user["state"] == selected_state) &
        (agg_user["year"] == selected_year)
    ]

    device_pref = (
        fallback_user.dropna(subset=["brand", "brand_count"])
        .groupby("brand", as_index=False)["brand_count"]
        .sum()
        .sort_values(by="brand_count", ascending=False)
    )

    if device_pref.empty:
        st.warning("Device-brand data is not available for the selected state and year.")
    else:
        st.info("Quarter-wise brand data is unavailable for this selection. Showing yearly device-brand data instead.")

if not device_pref.empty:
    with col3:
        fig_device_bar = px.bar(
            device_pref.head(10),
            x="brand",
            y="brand_count",
            color="brand",
            title="Top Smartphone Brands Used by PhonePe Customers",
            labels={"brand": "Brand", "brand_count": "Users"}
        )
        fig_device_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_device_bar, width="stretch")

    with col4:
        fig_device_pie = px.pie(
            device_pref.head(10),
            names="brand",
            values="brand_count",
            title="Device Brand Share",
            hole=0.35
        )
        st.plotly_chart(fig_device_pie, width="stretch")

st.markdown("---")


# -----------------------------
# 3. Quarterly Trend Analysis
# -----------------------------
st.subheader("📈 Quarterly Transaction Trend Across India")

trend_tx = (
    agg_tx.groupby(["year", "quarter"], as_index=False)["transaction_amount"]
    .sum()
)

trend_tx["period"] = trend_tx["year"].astype(str) + "-Q" + trend_tx["quarter"].astype(str)

fig_trend = px.line(
    trend_tx,
    x="period",
    y="transaction_amount",
    markers=True,
    title="Quarter-wise Transaction Amount Trend",
    labels={"period": "Year-Quarter", "transaction_amount": "Transaction Amount"}
)
st.plotly_chart(fig_trend, use_container_width=True)

st.markdown("---")

# -----------------------------
# 5. Top 10 States by Transaction Amount
# -----------------------------
st.subheader("🗺️ Top 10 States by Transaction Amount")

state_tx = (
    agg_tx.groupby("state", as_index=False)["transaction_amount"]
    .sum()
    .sort_values(by="transaction_amount", ascending=False)
    .head(10)
)

fig_state_tx = px.bar(
    state_tx,
    x="state",
    y="transaction_amount",
    color="state",
    title="Top Performing States by Transaction Value",
    labels={"state": "State", "transaction_amount": "Amount"}
)
fig_state_tx.update_layout(showlegend=False, xaxis_tickangle=-25)
st.plotly_chart(fig_state_tx, use_container_width=True)

st.markdown("---")

# -----------------------------
# 6. Top Districts / Users / Insurance Rankings
# -----------------------------
col7, col8, col9 = st.columns(3, vertical_alignment="top")

CHART_HEIGHT = 420
COMMON_MARGIN = dict(l=20, r=20, t=60, b=120)


with col7:
    st.subheader("🏆 Top Transaction Regions")
    tx_rank = (
        top_tx_filtered[top_tx_filtered["ranking_level"] == "district"]
        .groupby("entity_name", as_index=False)["transaction_amount"]
        .sum()
        .sort_values(by="transaction_amount", ascending=False)
        .head(10)
    )
    fig_top_tx = px.bar(
        tx_rank,
        x="entity_name",
        y="transaction_amount",
        color="entity_name",
        title="Top Districts by Transaction Value"
    )
    fig_top_tx.update_layout(showlegend=False, xaxis_tickangle=-35)
    st.plotly_chart(fig_top_tx, use_container_width=True)

with col8:
    st.subheader("👥 Top User Regions")
    user_rank = (
        top_user_filtered[top_user_filtered["ranking_level"] == "district"]
        .groupby("entity_name", as_index=False)["registered_users"]
        .sum()
        .sort_values(by="registered_users", ascending=False)
        .head(10)
    )
    fig_top_user = px.bar(
        user_rank,
        x="entity_name",
        y="registered_users",
        color="entity_name",
        title="Top Districts by Registered Users"
    )
    fig_top_user.update_layout(showlegend=False, xaxis_tickangle=-35)
    st.plotly_chart(fig_top_user, use_container_width=True)

with col9:
    st.subheader("🛡️ Top Insurance Regions")
    ins_rank = (
        top_ins_filtered[top_ins_filtered["ranking_level"] == "district"]
        .groupby("entity_name", as_index=False)["insurance_amount"]
        .sum()
        .sort_values(by="insurance_amount", ascending=False)
        .head(10)
    )
    fig_top_ins = px.bar(
        ins_rank,
        x="entity_name",
        y="insurance_amount",
        color="entity_name",
        title="Top Districts by Insurance Amount"
    )
    fig_top_ins.update_layout(showlegend=False, xaxis_tickangle=-35)
    st.plotly_chart(fig_top_ins, use_container_width=True)