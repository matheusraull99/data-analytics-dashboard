"""CLI: regenera os dados e constroi o dashboard Excel com timestamp."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from loguru import logger

from analytics import ingest, report
from analytics.config import settings
from analytics.generate import write_sales_csv


def run() -> Path:
    """Pipeline ponta a ponta: gerar dados -> limpar -> relatorio Excel.

    Returns:
        Caminho do arquivo .xlsx gerado.
    """
    settings.ensure_dirs()

    logger.info(
        "Gerando dataset sintetico com {} linhas (seed={})",
        settings.n_rows,
        settings.seed,
    )
    csv_path = write_sales_csv(
        settings.csv_path,
        n_rows=settings.n_rows,
        seed=settings.seed,
        start_date=settings.start_date,
        end_date=settings.end_date,
    )
    logger.success("CSV gravado em {}", csv_path)

    logger.info("Carregando e limpando dados")
    frame = ingest.load_clean(csv_path)
    logger.info("{} linhas validas apos limpeza", len(frame))

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = settings.output_dir / f"sales_dashboard_{timestamp}.xlsx"

    logger.info("Construindo dashboard Excel")
    result = report.build_excel_report(frame, output_path)
    logger.success("Dashboard gerado em {}", result)
    return result


def main() -> None:
    """Ponto de entrada do modulo (python -m analytics.main)."""
    run()


if __name__ == "__main__":
    main()
