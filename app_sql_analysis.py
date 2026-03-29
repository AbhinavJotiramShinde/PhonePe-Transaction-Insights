import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(page_title="PhonePe SQL Analysis Dashboard", layout="wide")
sns.set_theme(style="whitegrid")

# -----------------------------
# DB connection
# -----------------------------
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# -----------------------------
# Helpers
# -----------------------------
@st.cache_data
def get_filter_values():
    with engine.connect() as conn:
        years = pd.read_sql("SELECT DISTINCT year FROM aggregated_transaction ORDER BY year", conn)["year"].tolist()
        quarters = pd.read_sql("SELECT DISTINCT quarter FROM aggregated_transaction ORDER BY quarter", conn)["quarter"].tolist()
        states = pd.read_sql("SELECT DISTINCT state FROM aggregated_transaction ORDER BY state", conn)["state"].tolist()
    return years, quarters, states


@st.cache_data
def run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


def plot_bar(df, x, y, title, xlabel, ylabel, rotate=False):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=df, x=x, y=y, ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if rotate:
        plt.xticks(rotation=30, ha="right")
    st.pyplot(fig)


def plot_pie(df, values, labels, title):
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(df[values], labels=df[labels], autopct="%1.1f%%", startangle=90)
    ax.set_title(title)
    st.pyplot(fig)


def plot_line(df, x, y, title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(12, 5))
    sns.lineplot(data=df, x=x, y=y, marker="o", ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig)

# -----------------------------
# Sidebar
# -----------------------------
years, quarters, states = get_filter_values()

st.sidebar.header("🔎 Filter Data")
selected_year = st.sidebar.selectbox("Select Year", years, index=len(years) - 1)
selected_quarter = st.sidebar.selectbox("Select Quarter", quarters, index=0)
selected_state = st.sidebar.selectbox("Select State", states, index=0)

st.title("PhonePe Transaction Insights")
st.write("SQL-driven analysis visualized using Pandas, Matplotlib, and Seaborn.")

# -----------------------------
# KPI query outputs
# -----------------------------
kpi_sql = """
SELECT 
    COALESCE(SUM(transaction_count), 0) AS total_transaction_count,
    COALESCE(SUM(transaction_amount), 0) AS total_transaction_amount
FROM aggregated_transaction
WHERE year = :year AND quarter = :quarter AND state = :state
"""

user_kpi_sql = """
SELECT 
    COALESCE(MAX(registered_users), 0) AS total_registered_users,
    COALESCE(MAX(app_opens), 0) AS total_app_opens
FROM aggregated_user
WHERE year = :year AND quarter = :quarter AND state = :state
"""

ins_kpi_sql = """
SELECT 
    COALESCE(SUM(insurance_count), 0) AS total_insurance_count,
    COALESCE(SUM(insurance_amount), 0) AS total_insurance_amount
FROM aggregated_insurance
WHERE year = :year AND quarter = :quarter AND state = :state
"""

params = {"year": selected_year, "quarter": selected_quarter, "state": selected_state}

kpi_df = run_query(kpi_sql, params)
user_kpi_df = run_query(user_kpi_sql, params)
ins_kpi_df = run_query(ins_kpi_sql, params)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Transaction Count", f"{int(kpi_df.loc[0, 'total_transaction_count']):,}")
c2.metric("Transaction Amount", f"₹ {kpi_df.loc[0, 'total_transaction_amount']:,.2f}")
c3.metric("Registered Users", f"{int(user_kpi_df.loc[0, 'total_registered_users']):,}")
c4.metric("Insurance Amount", f"₹ {ins_kpi_df.loc[0, 'total_insurance_amount']:,.2f}")

st.markdown("---")

# =========================================================
# 1. Decoding Transaction Dynamics on PhonePe
# =========================================================
st.header("1. Decoding Transaction Dynamics on PhonePe")

tx_case_sql = """
SELECT 
    transaction_name,
    SUM(transaction_count) AS total_transaction_count,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
WHERE year = :year AND quarter = :quarter AND state = :state
GROUP BY transaction_name
ORDER BY total_transaction_amount DESC
"""

tx_case_df = run_query(tx_case_sql, params)

if tx_case_df.empty:
    st.warning("No transaction data available for the selected filters.")
else:
    a, b = st.columns(2)
    with a:
        plot_bar(
            tx_case_df,
            "transaction_name",
            "total_transaction_amount",
            f"Transaction Amount by Category in {selected_state.title()} (Q{selected_quarter}, {selected_year})",
            "Category",
            "Amount",
            rotate=True
        )
    with b:
        plot_pie(
            tx_case_df,
            "total_transaction_count",
            "transaction_name",
            "Transaction Volume Share"
        )

st.markdown("---")

# =========================================================
# 2. Device Dominance and User Engagement Analysis
# =========================================================
st.header("2. Device Dominance and User Engagement Analysis")

device_sql = """
SELECT 
    brand,
    SUM(brand_count) AS total_brand_users
FROM aggregated_user
WHERE year = :year 
  AND quarter = :quarter
  AND state = :state
  AND brand IS NOT NULL
GROUP BY brand
ORDER BY total_brand_users DESC
"""

device_df = run_query(device_sql, params)

if device_df.empty:
    fallback_sql = """
    SELECT 
        brand,
        SUM(brand_count) AS total_brand_users
    FROM aggregated_user
    WHERE year = :year
      AND state = :state
      AND brand IS NOT NULL
    GROUP BY brand
    ORDER BY total_brand_users DESC
    """
    device_df = run_query(fallback_sql, {"year": selected_year, "state": selected_state})
    if not device_df.empty:
        st.info("Quarter-wise device data unavailable. Showing yearly device data instead.")

if device_df.empty:
    st.warning("No device brand data available for the selected filters.")
else:
    a, b = st.columns(2)
    with a:
        plot_bar(
            device_df.head(10),
            "brand",
            "total_brand_users",
            f"Top Smartphone Brands in {selected_state.title()} ({selected_year})",
            "Brand",
            "Users",
            rotate=True
        )
    with b:
        plot_pie(
            device_df.head(10),
            "total_brand_users",
            "brand",
            "Device Brand Share"
        )

st.markdown("---")

# =========================================================
# 3. Insurance Penetration and Growth Potential Analysis
# =========================================================
st.header("3. Insurance Penetration and Growth Potential Analysis")

ins_case_sql = """
SELECT 
    insurance_name,
    SUM(insurance_count) AS total_insurance_count,
    SUM(insurance_amount) AS total_insurance_amount
FROM aggregated_insurance
WHERE year = :year AND quarter = :quarter AND state = :state
GROUP BY insurance_name
ORDER BY total_insurance_amount DESC
"""

ins_case_df = run_query(ins_case_sql, params)

if ins_case_df.empty:
    st.warning("No insurance data available for the selected filters.")
else:
    a, b = st.columns(2)
    with a:
        plot_bar(
            ins_case_df,
            "insurance_name",
            "total_insurance_amount",
            f"Insurance Amount by Category in {selected_state.title()} (Q{selected_quarter}, {selected_year})",
            "Insurance Category",
            "Amount",
            rotate=True
        )
    with b:
        plot_pie(
            ins_case_df,
            "total_insurance_count",
            "insurance_name",
            "Insurance Transaction Share"
        )

st.markdown("---")

# =========================================================
# 4. Transaction Analysis for Market Expansion
# =========================================================
st.header("4. Transaction Analysis for Market Expansion")

top_states_sql = """
SELECT 
    state,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY state
ORDER BY total_transaction_amount DESC
LIMIT 10
"""

top_districts_sql = """
SELECT 
    entity_name AS district,
    SUM(transaction_amount) AS total_transaction_amount
FROM top_transaction
WHERE ranking_level = 'district'
  AND year = :year
  AND quarter = :quarter
GROUP BY entity_name
ORDER BY total_transaction_amount DESC
LIMIT 10
"""

top_states_df = run_query(top_states_sql)
top_districts_df = run_query(top_districts_sql, {"year": selected_year, "quarter": selected_quarter})

a, b = st.columns(2)
with a:
    plot_bar(
        top_states_df,
        "state",
        "total_transaction_amount",
        "Top 10 States by Transaction Amount",
        "State",
        "Amount",
        rotate=True
    )
with b:
    if top_districts_df.empty:
        st.warning("No district transaction ranking data available.")
    else:
        plot_bar(
            top_districts_df,
            "district",
            "total_transaction_amount",
            f"Top 10 Districts by Transaction Amount (Q{selected_quarter}, {selected_year})",
            "District",
            "Amount",
            rotate=True
        )

st.markdown("---")

# =========================================================
# 5. User Engagement and Growth Strategy
# =========================================================
st.header("5. User Engagement and Growth Strategy")

top_user_states_sql = """
SELECT 
    state,
    MAX(registered_users) AS total_registered_users
FROM aggregated_user
GROUP BY state
ORDER BY total_registered_users DESC
LIMIT 10
"""

top_user_districts_sql = """
SELECT 
    entity_name AS district,
    SUM(registered_users) AS total_registered_users
FROM top_user
WHERE ranking_level = 'district'
  AND year = :year
  AND quarter = :quarter
GROUP BY entity_name
ORDER BY total_registered_users DESC
LIMIT 10
"""

top_user_states_df = run_query(top_user_states_sql)
top_user_districts_df = run_query(top_user_districts_sql, {"year": selected_year, "quarter": selected_quarter})

a, b = st.columns(2)
with a:
    plot_bar(
        top_user_states_df,
        "state",
        "total_registered_users",
        "Top 10 States by Registered Users",
        "State",
        "Registered Users",
        rotate=True
    )
with b:
    if top_user_districts_df.empty:
        st.warning("No district user ranking data available.")
    else:
        plot_bar(
            top_user_districts_df,
            "district",
            "total_registered_users",
            f"Top 10 Districts by Registered Users (Q{selected_quarter}, {selected_year})",
            "District",
            "Registered Users",
            rotate=True
        )

st.markdown("---")

# =========================================================
# Additional SQL-driven Trend Analysis
# =========================================================
st.header("Additional Trend Analysis")

trend_sql = """
SELECT 
    year,
    quarter,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY year, quarter
ORDER BY year, quarter
"""

trend_df = run_query(trend_sql)
trend_df["period"] = trend_df["year"].astype(str) + "-Q" + trend_df["quarter"].astype(str)

plot_line(
    trend_df,
    "period",
    "total_transaction_amount",
    "Quarter-wise Transaction Amount Trend Across India",
    "Year-Quarter",
    "Transaction Amount"
)

st.markdown("---")
st.caption("Built from SQL query outputs using Streamlit, Pandas, Matplotlib, and Seaborn.")