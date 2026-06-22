"""Testes das funcoes de metricas de negocio."""

from __future__ import annotations

import pandas as pd
import pytest

from analytics import ingest, metrics


@pytest.fixture
def fixture_clean() -> pd.DataFrame:
    raw = pd.DataFrame(
        {
            "date": ["2024-01-10", "2024-01-20", "2024-02-15", "2024-02-25"],
            "region": ["Sul", "Sudeste", "Sul", "Sudeste"],
            "product_category": ["Casa", "Eletronicos", "Casa", "Casa"],
            "channel": ["Online", "Loja Fisica", "Online", "Online"],
            "units": [2, 1, 3, 1],
            "unit_price": [50.0, 200.0, 50.0, 50.0],
            "revenue": [100.0, 200.0, 150.0, 50.0],
            "customer_segment": ["Varejo", "Corporativo", "Varejo", "Varejo"],
        }
    )
    return ingest.clean(raw)


def test_total_revenue(fixture_clean: pd.DataFrame) -> None:
    assert metrics.total_revenue(fixture_clean) == 500.0


def test_total_units(fixture_clean: pd.DataFrame) -> None:
    assert metrics.total_units(fixture_clean) == 7


def test_average_order_value(fixture_clean: pd.DataFrame) -> None:
    assert metrics.average_order_value(fixture_clean) == 125.0


def test_revenue_by_region(fixture_clean: pd.DataFrame) -> None:
    result = metrics.revenue_by_region(fixture_clean)
    sul = result.loc[result["region"] == "Sul", "revenue"].iloc[0]
    sudeste = result.loc[result["region"] == "Sudeste", "revenue"].iloc[0]
    assert sul == 250.0
    assert sudeste == 250.0


def test_revenue_by_category(fixture_clean: pd.DataFrame) -> None:
    result = metrics.revenue_by_category(fixture_clean)
    casa = result.loc[result["product_category"] == "Casa", "revenue"].iloc[0]
    assert casa == 300.0
    # Ordenado decrescente: Casa primeiro.
    assert result.iloc[0]["product_category"] == "Casa"


def test_revenue_by_month(fixture_clean: pd.DataFrame) -> None:
    result = metrics.revenue_by_month(fixture_clean)
    assert result.loc[result["month_label"] == "2024-01", "revenue"].iloc[0] == 300.0
    assert result.loc[result["month_label"] == "2024-02", "revenue"].iloc[0] == 200.0


def test_channel_mix_shares_sum_to_100(fixture_clean: pd.DataFrame) -> None:
    result = metrics.channel_mix(fixture_clean)
    assert round(result["share_pct"].sum(), 2) == 100.0


def test_mom_growth(fixture_clean: pd.DataFrame) -> None:
    result = metrics.mom_growth(fixture_clean)
    # Jan=300, Fev=200 => crescimento -33.33%.
    feb = result.loc[result["month_label"] == "2024-02", "mom_growth_pct"].iloc[0]
    assert feb == pytest.approx(-33.33, abs=0.01)


def test_top_products_respects_n(fixture_clean: pd.DataFrame) -> None:
    assert len(metrics.top_products(fixture_clean, n=1)) == 1


def test_kpi_summary_keys(fixture_clean: pd.DataFrame) -> None:
    summary = metrics.kpi_summary(fixture_clean)
    assert summary["total_revenue"] == 500.0
    assert summary["order_count"] == 4
    assert summary["regions"] == 2
