from __future__ import annotations
from pathlib import Path
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sales.csv"

@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    for col in ["country", "channel"]:
        df[col] = df[col].fillna("Unknown")
    missing_rev = df["revenue"].isna()
    df.loc[missing_rev, "revenue"] = (
        df.loc[missing_rev, "unit_price"] * df.loc[missing_rev, "quantity"] * (1 - df.loc[missing_rev, "discount_rate"])
    ).round(2)
    df = df.dropna(subset=["order_date"]).copy()
    return df

def compute_kpis(df: pd.DataFrame) -> dict:
    total_revenue = float(df["revenue"].sum())
    orders = int(df["order_id"].nunique())
    customers = int(df["customer_id"].nunique())
    aov = total_revenue / orders if orders else 0.0
    return {"Total revenue": total_revenue, "Orders": orders, "Customers": customers, "AOV": aov}

def main() -> None:
    st.set_page_config(page_title="KPI Dashboard — Ventas", layout="wide")
    st.title("📊 KPI Dashboard — Ventas (2023–2024)")
    st.caption("Proyecto de portfolio: filtros + KPIs + visualización.")

    df = load_data()

    st.sidebar.header("Filtros")
    min_date, max_date = df["order_date"].min(), df["order_date"].max()
    date_range = st.sidebar.date_input("Rango de fechas", (min_date.date(), max_date.date()))
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])

    countries = ["(Todos)"] + sorted(df["country"].unique().tolist())
    channels = ["(Todos)"] + sorted(df["channel"].unique().tolist())
    categories = ["(Todos)"] + sorted(df["category"].unique().tolist())

    ctry = st.sidebar.selectbox("País", countries, index=0)
    ch = st.sidebar.selectbox("Canal", channels, index=0)
    cat = st.sidebar.selectbox("Categoría", categories, index=0)

    dff = df[(df["order_date"] >= start) & (df["order_date"] <= end)].copy()
    if ctry != "(Todos)":
        dff = dff[dff["country"] == ctry]
    if ch != "(Todos)":
        dff = dff[dff["channel"] == ch]
    if cat != "(Todos)":
        dff = dff[dff["category"] == cat]

    k = compute_kpis(dff)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total revenue", f"{k['Total revenue']:.2f} €")
    c2.metric("Orders", f"{k['Orders']}")
    c3.metric("Customers", f"{k['Customers']}")
    c4.metric("AOV", f"{k['AOV']:.2f} €")

    left, right = st.columns(2)
    with left:
        st.subheader("Revenue mensual")
        monthly = (
            dff.assign(month=dff["order_date"].dt.to_period("M").dt.to_timestamp())
            .groupby("month", as_index=False)["revenue"].sum()
            .sort_values("month")
        )
        fig = plt.figure()
        plt.plot(monthly["month"], monthly["revenue"], marker="o")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        st.pyplot(fig)

    with right:
        st.subheader("Revenue por categoría")
        by_cat = dff.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        fig2 = plt.figure()
        plt.bar(by_cat["category"], by_cat["revenue"])
        plt.xticks(rotation=15, ha="right")
        plt.tight_layout()
        st.pyplot(fig2)

    st.subheader("Top productos")
    top = (
        dff.groupby("product", as_index=False)["revenue"].sum()
        .sort_values("revenue", ascending=False)
        .head(10)
    )
    st.dataframe(top, use_container_width=True)

    st.subheader("Datos (muestra)")
    st.dataframe(dff.head(50), use_container_width=True)

if __name__ == "__main__":
    main()
