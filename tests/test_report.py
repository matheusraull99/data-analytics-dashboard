"""Testes da geracao do relatorio Excel."""

from __future__ import annotations

import openpyxl
import pandas as pd

from analytics import ingest, report
from analytics.generate import generate_sales

EXPECTED_SHEETS = {
    "Summary",
    "Por Regiao",
    "Por Categoria",
    "Mix de Canais",
    "MoM Growth",
}


def _clean_frame() -> pd.DataFrame:
    return ingest.clean(generate_sales(n_rows=400, seed=11))


def test_report_creates_file(tmp_path) -> None:
    out = report.build_excel_report(_clean_frame(), tmp_path / "dash.xlsx")
    assert out.exists()
    assert out.stat().st_size > 0


def test_report_has_expected_sheets(tmp_path) -> None:
    out = report.build_excel_report(_clean_frame(), tmp_path / "dash.xlsx")
    wb = openpyxl.load_workbook(out)
    assert EXPECTED_SHEETS.issubset(set(wb.sheetnames))


def test_summary_sheet_has_title(tmp_path) -> None:
    out = report.build_excel_report(_clean_frame(), tmp_path / "dash.xlsx")
    wb = openpyxl.load_workbook(out)
    ws = wb["Summary"]
    assert ws["A1"].value == "Sales Analytics Dashboard"


def test_region_sheet_has_data(tmp_path) -> None:
    out = report.build_excel_report(_clean_frame(), tmp_path / "dash.xlsx")
    wb = openpyxl.load_workbook(out)
    ws = wb["Por Regiao"]
    assert ws["A1"].value == "region"
    assert ws.max_row > 1
