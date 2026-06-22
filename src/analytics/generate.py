"""Gerador de dados sinteticos de vendas (puro Python + pandas, sem rede)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]
CATEGORIES = ["Eletronicos", "Vestuario", "Casa", "Esporte", "Beleza", "Livros"]
CHANNELS = ["Online", "Loja Fisica", "Marketplace", "Telefone"]
SEGMENTS = ["Varejo", "Atacado", "Corporativo"]

# Faixas de preco por categoria (min, max) em BRL.
_PRICE_RANGES = {
    "Eletronicos": (250.0, 4500.0),
    "Vestuario": (40.0, 350.0),
    "Casa": (60.0, 1200.0),
    "Esporte": (50.0, 900.0),
    "Beleza": (20.0, 280.0),
    "Livros": (25.0, 150.0),
}


def generate_sales(
    n_rows: int = 2000,
    seed: int = 42,
    start_date: str = "2024-01-01",
    end_date: str = "2024-12-31",
) -> pd.DataFrame:
    """Gera um DataFrame de vendas sintetico e deterministico.

    Args:
        n_rows: numero de linhas (transacoes) a gerar.
        seed: semente do gerador para reprodutibilidade.
        start_date: data inicial (inclusive) das transacoes.
        end_date: data final (inclusive) das transacoes.

    Returns:
        DataFrame com colunas: date, region, product_category, channel,
        units, unit_price, revenue, customer_segment.
    """
    rng = np.random.default_rng(seed)

    date_range = pd.date_range(start=start_date, end=end_date, freq="D")
    # Sazonalidade leve: pesos maiores no fim do ano.
    phase = np.linspace(0, 3 * np.pi, len(date_range)) ** 2 % np.pi
    day_weights = 1.0 + 0.6 * np.sin(phase)
    day_weights = day_weights / day_weights.sum()
    dates = rng.choice(date_range, size=n_rows, p=day_weights)

    regions = rng.choice(REGIONS, size=n_rows, p=[0.42, 0.21, 0.18, 0.11, 0.08])
    categories = rng.choice(CATEGORIES, size=n_rows)
    channels = rng.choice(CHANNELS, size=n_rows, p=[0.45, 0.25, 0.22, 0.08])
    segments = rng.choice(SEGMENTS, size=n_rows, p=[0.7, 0.2, 0.1])

    units = rng.integers(1, 12, size=n_rows)

    unit_prices = np.empty(n_rows, dtype=float)
    for cat, (low, high) in _PRICE_RANGES.items():
        mask = categories == cat
        unit_prices[mask] = rng.uniform(low, high, size=mask.sum())
    unit_prices = np.round(unit_prices, 2)

    revenue = np.round(units * unit_prices, 2)

    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(dates),
            "region": regions,
            "product_category": categories,
            "channel": channels,
            "units": units,
            "unit_price": unit_prices,
            "revenue": revenue,
            "customer_segment": segments,
        }
    )
    return frame.sort_values("date").reset_index(drop=True)


def write_sales_csv(
    path: str | Path,
    n_rows: int = 2000,
    seed: int = 42,
    start_date: str = "2024-01-01",
    end_date: str = "2024-12-31",
) -> Path:
    """Gera os dados e escreve em CSV, retornando o caminho gerado."""
    frame = generate_sales(
        n_rows=n_rows, seed=seed, start_date=start_date, end_date=end_date
    )
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(out, index=False, encoding="utf-8")
    return out
