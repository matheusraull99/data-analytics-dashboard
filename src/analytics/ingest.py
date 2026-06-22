"""Ingestao e limpeza dos dados de vendas (pandas, funcoes puras)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "date",
    "region",
    "product_category",
    "channel",
    "units",
    "unit_price",
    "revenue",
    "customer_segment",
]


def load_csv(path: str | Path) -> pd.DataFrame:
    """Carrega o CSV de vendas em um DataFrame bruto."""
    return pd.read_csv(path)


def parse_dates(frame: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    """Converte a coluna de data para datetime, descartando datas invalidas."""
    out = frame.copy()
    out[column] = pd.to_datetime(out[column], errors="coerce")
    return out.dropna(subset=[column])


def coerce_types(frame: pd.DataFrame) -> pd.DataFrame:
    """Forca tipos numericos nas colunas quantitativas."""
    out = frame.copy()
    for col in ("units", "unit_price", "revenue"):
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def derive_revenue(frame: pd.DataFrame) -> pd.DataFrame:
    """Deriva revenue = units * unit_price onde estiver ausente."""
    out = frame.copy()
    if "revenue" not in out.columns:
        out["revenue"] = pd.NA
    missing = out["revenue"].isna()
    derived = (out.loc[missing, "units"] * out.loc[missing, "unit_price"]).round(2)
    out.loc[missing, "revenue"] = derived
    return out


def drop_invalid_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicatas e linhas sem valores essenciais ou nao positivos."""
    out = frame.drop_duplicates()
    essential = ["region", "product_category", "units", "unit_price", "revenue"]
    out = out.dropna(subset=essential)
    out = out[(out["units"] > 0) & (out["unit_price"] > 0) & (out["revenue"] > 0)]
    return out.reset_index(drop=True)


def add_time_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Adiciona colunas derivadas de tempo (month, year, month_label)."""
    out = frame.copy()
    out["year"] = out["date"].dt.year
    out["month"] = out["date"].dt.to_period("M").dt.to_timestamp()
    out["month_label"] = out["date"].dt.strftime("%Y-%m")
    return out


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    """Pipeline de limpeza completo: datas, tipos, revenue, filtros e features."""
    out = parse_dates(frame)
    out = coerce_types(out)
    out = derive_revenue(out)
    out = drop_invalid_rows(out)
    out = add_time_features(out)
    return out.sort_values("date").reset_index(drop=True)


def load_clean(path: str | Path) -> pd.DataFrame:
    """Atalho: carrega o CSV e aplica o pipeline de limpeza."""
    return clean(load_csv(path))
