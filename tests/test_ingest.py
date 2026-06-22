"""Testes do pipeline de ingestao e limpeza."""

from __future__ import annotations

import pandas as pd

from analytics import ingest


def test_clean_removes_duplicates_and_bad_dates(small_clean: pd.DataFrame) -> None:
    # 5 linhas brutas: 1 duplicata + 1 data invalida => 3 linhas validas.
    assert len(small_clean) == 3


def test_clean_parses_dates(small_clean: pd.DataFrame) -> None:
    assert pd.api.types.is_datetime64_any_dtype(small_clean["date"])


def test_derive_revenue_fills_missing() -> None:
    raw = pd.DataFrame(
        {
            "units": [3, 2],
            "unit_price": [10.0, 5.0],
            "revenue": [None, 10.0],
        }
    )
    out = ingest.derive_revenue(ingest.coerce_types(raw))
    assert out.loc[0, "revenue"] == 30.0
    assert out.loc[1, "revenue"] == 10.0


def test_drop_invalid_removes_nonpositive() -> None:
    raw = pd.DataFrame(
        {
            "region": ["Sul", "Sul"],
            "product_category": ["Casa", "Casa"],
            "units": [1, 0],
            "unit_price": [10.0, 10.0],
            "revenue": [10.0, 0.0],
        }
    )
    out = ingest.drop_invalid_rows(raw)
    assert len(out) == 1


def test_time_features_added(small_clean: pd.DataFrame) -> None:
    for col in ("year", "month", "month_label"):
        assert col in small_clean.columns
    assert small_clean["month_label"].iloc[0] == "2024-01"
