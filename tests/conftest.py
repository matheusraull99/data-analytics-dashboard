"""Fixtures compartilhadas para os testes."""

from __future__ import annotations

import pandas as pd
import pytest

from analytics import ingest


@pytest.fixture
def small_raw() -> pd.DataFrame:
    """DataFrame bruto pequeno com duplicata, NaN e revenue ausente."""
    return pd.DataFrame(
        {
            "date": ["2024-01-05", "2024-01-05", "2024-02-10", "2024-02-20", "bad-date"],
            "region": ["Sul", "Sul", "Sudeste", "Sudeste", "Norte"],
            "product_category": ["Casa", "Casa", "Eletronicos", "Livros", "Casa"],
            "channel": ["Online", "Online", "Loja Fisica", "Online", "Online"],
            "units": [2, 2, 1, 4, 1],
            "unit_price": [50.0, 50.0, 1000.0, 25.0, 10.0],
            # revenue ausente na 3a linha (sera derivado); duplicata na 1a/2a.
            "revenue": [100.0, 100.0, None, 100.0, 10.0],
            "customer_segment": ["Varejo", "Varejo", "Corporativo", "Varejo", "Varejo"],
        }
    )


@pytest.fixture
def small_clean(small_raw: pd.DataFrame) -> pd.DataFrame:
    """Versao limpa do DataFrame pequeno."""
    return ingest.clean(small_raw)
