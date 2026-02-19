import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

st.set_page_config(page_title="E-com Command Center", page_icon="📦", layout="wide")

# ── Header ─────────────────────────────────────────────────────────
st.title("📦 E-commerce Intelligence Dashboard")
st.caption("Real-time AI-powered customer intent analysis")

# ── Database connection ────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./orchestrator.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

try:
    df = pd.read_sql("SELECT * FROM webhook_logs ORDER BY timestamp DESC", engine)

    # ── Sidebar filters ───────────────────────────────────────────
    st.sidebar.header("🔍 Filters")
    show_vips = st.sidebar.checkbox("Show VIPs Only")
    if show_vips:
        df = df[df["analysis_summary"].str.contains("VIP: True", na=False)]

    intent_filter = st.sidebar.multiselect(
        "Filter by Intent",
        options=["PURCHASE", "REFUND", "WISMO", "SPAM"],
        default=[],
    )
    if intent_filter:
        df = df[df["intent"].isin(intent_filter)]

    min_urgency = st.sidebar.slider("Minimum Urgency", 1, 10, 1)
    df = df[df["urgency"] >= min_urgency]

    # ── Metrics row ────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Tickets", len(df))
    m2.metric("🔴 Critical (9+)", len(df[df["urgency"] >= 9]))
    m3.metric("💸 Refund Requests", len(df[df["intent"] == "REFUND"]))
    m4.metric("🛒 Purchase Intent", len(df[df["intent"] == "PURCHASE"]))

    st.divider()

    # ── Data table ─────────────────────────────────────────────────
    st.subheader("📋 Webhook Log")
    st.dataframe(df, use_container_width=True, hide_index=True)

except Exception:
    st.info("🕐 No data received yet. Send a webhook to begin.")
