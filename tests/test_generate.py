"""Testes do gerador de dados sinteticos."""

from __future__ import annotations

import pandas as pd

from analytics.generate import generate_sales, write_sales_csv

EXPECTED_COLUMNS = [
    "date",
    "region",
    "product_category",
    "channel",
    "units",
    "unit_price",
    "revenue",
    "customer_segment",
]


def test_generate_shape_and_columns() -> None:
    frame = generate_sales(n_rows=500, seed=7)
    assert len(frame) == 500
    assert list(frame.columns) == EXPECTED_COLUMNS


def test_generate_is_deterministic() -> None:
    a = generate_sales(n_rows=300, seed=123)
    b = generate_sales(n_rows=300, seed=123)
    pd.testing.assert_frame_equal(a, b)


def test_generate_different_seeds_differ() -> None:
    a = generate_sales(n_rows=300, seed=1)
    b = generate_sales(n_rows=300, seed=2)
    assert not a.equals(b)


def test_revenue_consistency() -> None:
    frame = generate_sales(n_rows=200, seed=5)
    expected = (frame["units"] * frame["unit_price"]).round(2)
    pd.testing.assert_series_equal(frame["revenue"], expected, check_names=False)


def test_write_sales_csv(tmp_path) -> None:
    out = write_sales_csv(tmp_path / "sales.csv", n_rows=100, seed=9)
    assert out.exists()
    reloaded = pd.read_csv(out)
    assert len(reloaded) == 100
