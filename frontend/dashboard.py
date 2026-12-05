
import time
from datetime import datetime

import pandas as pd
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="Real-Time AI Fraud Detection",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Real-Time AI Fraud Detection")
st.caption("Live transaction monitoring and machine learning fraud alerts")

refresh_interval = st.sidebar.selectbox(
    "Auto refresh interval",
    options=[5, 10, 15, 30, 60],
    index=1,
    format_func=lambda value: f"{value} seconds"
)


def fetch_api_data(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"API connection failed: {error}")
        return None


@st.fragment(run_every=refresh_interval)
def show_dashboard():
    health = fetch_api_data("/health")

    if health is None:
        st.warning("Make sure FastAPI and Redis are running.")
        return

    if health.get("redis_status") != "connected":
        st.warning("Redis is not connected.")
        return

    summary = fetch_api_data("/fraud/summary")
    transactions_data = fetch_api_data("/transactions?limit=100")
    alerts_data = fetch_api_data("/fraud/alerts?limit=100")

    if summary is None or transactions_data is None or alerts_data is None:
        return

    total = summary.get("total_transactions", 0)
    fraud = summary.get("fraud_transactions", 0)
    normal = summary.get("normal_transactions", 0)
    fraud_percentage = summary.get("fraud_percentage", 0)

    st.success("API connected | Redis connected")

    st.subheader("Transaction Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Transactions", f"{total:,}")
    col2.metric("Fraud Detected", f"{fraud:,}")
    col3.metric("Normal Transactions", f"{normal:,}")
    col4.metric("Fraud Percentage", f"{fraud_percentage:.2f}%")

    st.divider()

    chart_col, info_col = st.columns([2, 1])

    with chart_col:
        st.subheader("Transaction Distribution")

        chart_data = pd.DataFrame({
            "Transaction Type": ["Normal", "Fraud"],
            "Count": [normal, fraud]
        })

        st.bar_chart(
            chart_data.set_index("Transaction Type")
        )

    with info_col:
        st.subheader("System Status")

        st.write("**API:** Healthy")
        st.write("**Redis:** Connected")
        st.write("**Refresh interval:**", f"{refresh_interval} seconds")
        st.write(
            "**Last updated:**",
            datetime.now().strftime("%H:%M:%S")
        )

    st.divider()

    st.subheader("Recent Transactions")

    transactions = transactions_data.get("transactions", [])

    if transactions:
        transaction_df = pd.DataFrame(transactions)

        display_columns = [
            column for column in [
                "transaction_id",
                "amount",
                "transaction_type",
                "merchant",
                "location",
                "timestamp",
                "predicted_fraud",
                "fraud_probability"
            ]
            if column in transaction_df.columns
        ]

        transaction_df = transaction_df[display_columns]

        if "predicted_fraud" in transaction_df.columns:
            transaction_df["prediction"] = transaction_df[
                "predicted_fraud"
            ].map({
                1: "FRAUD",
                0: "NORMAL"
            })

        if "fraud_probability" in transaction_df.columns:
            transaction_df["fraud_probability"] = (
                transaction_df["fraud_probability"] * 100
            ).round(2)

        st.dataframe(
            transaction_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No transactions available yet.")

    st.divider()

    st.subheader("🚨 Fraud Alerts")

    alerts = alerts_data.get("alerts", [])

    st.metric(
        "Total Predicted Fraud Alerts",
        alerts_data.get("total_alerts", 0)
    )

    if alerts:
        alerts_df = pd.DataFrame(alerts)

        alert_columns = [
            column for column in [
                "transaction_id",
                "amount",
                "transaction_type",
                "merchant",
                "location",
                "timestamp",
                "fraud_probability"
            ]
            if column in alerts_df.columns
        ]

        alerts_df = alerts_df[alert_columns]

        if "fraud_probability" in alerts_df.columns:
            alerts_df["fraud_probability"] = (
                alerts_df["fraud_probability"] * 100
            ).round(2)

        st.dataframe(
            alerts_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No fraud alerts detected.")


show_dashboard()
