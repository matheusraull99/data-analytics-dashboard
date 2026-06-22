"""Funcoes de metricas de negocio (puras, retornam DataFrames/dicts)."""

from __future__ import annotations

import pandas as pd


def total_revenue(frame: pd.DataFrame) -> float:
    """Receita total."""
    return float(frame["revenue"].sum())


def total_units(frame: pd.DataFrame) -> int:
    """Total de unidades vendidas."""
    return int(frame["units"].sum())


def order_count(frame: pd.DataFrame) -> int:
    """Quantidade de transacoes."""
    return int(len(frame))


def average_order_value(frame: pd.DataFrame) -> float:
    """Ticket medio (AOV) = receita total / numero de pedidos."""
    orders = order_count(frame)
    if orders == 0:
        return 0.0
    return round(total_revenue(frame) / orders, 2)


def revenue_by_region(frame: pd.DataFrame) -> pd.DataFrame:
    """Receita agregada por regiao, ordenada do maior para o menor."""
    out = (
        frame.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    out["revenue"] = out["revenue"].round(2)
    return out


def revenue_by_category(frame: pd.DataFrame) -> pd.DataFrame:
    """Receita agregada por categoria de produto."""
    out = (
        frame.groupby("product_category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    out["revenue"] = out["revenue"].round(2)
    return out


def revenue_by_month(frame: pd.DataFrame) -> pd.DataFrame:
    """Receita agregada por mes (coluna month_label, ordenada cronologicamente)."""
    out = (
        frame.groupby("month_label", as_index=False)["revenue"]
        .sum()
        .sort_values("month_label")
        .reset_index(drop=True)
    )
    out["revenue"] = out["revenue"].round(2)
    return out


def top_products(frame: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Top N categorias por receita (proxy de produtos)."""
    return revenue_by_category(frame).head(n).reset_index(drop=True)


def channel_mix(frame: pd.DataFrame) -> pd.DataFrame:
    """Mix de canais: receita e participacao percentual por canal."""
    out = (
        frame.groupby("channel", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    total = out["revenue"].sum()
    out["share_pct"] = (out["revenue"] / total * 100).round(2) if total else 0.0
    out["revenue"] = out["revenue"].round(2)
    return out


def mom_growth(frame: pd.DataFrame) -> pd.DataFrame:
    """Crescimento mes a mes (MoM) da receita em percentual."""
    monthly = revenue_by_month(frame)
    monthly = monthly.copy()
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100).round(2)
    return monthly


def kpi_summary(frame: pd.DataFrame) -> dict[str, float | int]:
    """Resumo dos principais KPIs em um dicionario."""
    return {
        "total_revenue": round(total_revenue(frame), 2),
        "total_units": total_units(frame),
        "order_count": order_count(frame),
        "average_order_value": average_order_value(frame),
        "regions": int(frame["region"].nunique()),
        "categories": int(frame["product_category"].nunique()),
    }
