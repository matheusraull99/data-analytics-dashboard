"""Dashboard interativo em Streamlit (KPIs, filtros e graficos)."""

from __future__ import annotations

import pandas as pd

from analytics import ingest, metrics
from analytics.config import settings
from analytics.generate import write_sales_csv


def load_data() -> pd.DataFrame:
    """Carrega os dados limpos, gerando o CSV sintetico se necessario."""
    if not settings.csv_path.exists():
        settings.ensure_dirs()
        write_sales_csv(
            settings.csv_path,
            n_rows=settings.n_rows,
            seed=settings.seed,
            start_date=settings.start_date,
            end_date=settings.end_date,
        )
    return ingest.load_clean(settings.csv_path)


def render() -> None:
    """Renderiza o dashboard. Importado por streamlit run."""
    import streamlit as st

    st.set_page_config(
        page_title="Sales Analytics Dashboard",
        page_icon=":bar_chart:",
        layout="wide",
    )
    st.title(":bar_chart: Sales Analytics Dashboard")
    st.caption("Painel interativo de vendas - projeto de portfolio BI/Data Analytics")

    frame = st.cache_data(load_data)()

    # --- Filtros (sidebar) ----------------------------------------------
    st.sidebar.header("Filtros")
    regions = sorted(frame["region"].unique())
    selected_regions = st.sidebar.multiselect("Regiao", regions, default=regions)

    min_date = frame["date"].min().date()
    max_date = frame["date"].max().date()
    date_range = st.sidebar.date_input(
        "Periodo", value=(min_date, max_date), min_value=min_date, max_value=max_date
    )

    filtered = frame[frame["region"].isin(selected_regions)]
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = date_range
        filtered = filtered[
            (filtered["date"].dt.date >= start) & (filtered["date"].dt.date <= end)
        ]

    if filtered.empty:
        st.warning("Nenhum dado para os filtros selecionados.")
        return

    # --- KPI cards ------------------------------------------------------
    kpis = metrics.kpi_summary(filtered)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita Total", f"R$ {kpis['total_revenue']:,.2f}")
    c2.metric("Ticket Medio", f"R$ {kpis['average_order_value']:,.2f}")
    c3.metric("Pedidos", f"{kpis['order_count']:,}")
    c4.metric("Unidades", f"{kpis['total_units']:,}")

    # --- Graficos -------------------------------------------------------
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Receita por Mes")
        by_month = metrics.revenue_by_month(filtered).set_index("month_label")
        st.bar_chart(by_month["revenue"])
    with col_b:
        st.subheader("Receita por Categoria")
        by_cat = metrics.revenue_by_category(filtered).set_index("product_category")
        st.bar_chart(by_cat["revenue"])

    st.subheader("Mix de Canais")
    st.dataframe(metrics.channel_mix(filtered), use_container_width=True)

    st.subheader("Detalhe das Transacoes")
    st.dataframe(filtered.head(500), use_container_width=True)


if __name__ == "__main__":
    render()
