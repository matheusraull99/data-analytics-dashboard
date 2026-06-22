"""Geracao do dashboard em Excel via XlsxWriter (KPIs, graficos e detalhes)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from analytics import metrics

_HEADER_FMT = {
    "bold": True,
    "font_color": "#FFFFFF",
    "bg_color": "#1F4E78",
    "border": 1,
    "align": "center",
    "valign": "vcenter",
}
_TITLE_FMT = {"bold": True, "font_size": 18, "font_color": "#1F4E78"}
_KPI_LABEL_FMT = {
    "bold": True,
    "font_color": "#444444",
    "bg_color": "#DDEBF7",
    "border": 1,
}
_KPI_VALUE_FMT = {"font_size": 14, "bold": True, "border": 1, "align": "right"}
_MONEY_FMT = {"num_format": "R$ #,##0.00", "border": 1}
_INT_FMT = {"num_format": "#,##0", "border": 1}
_PCT_FMT = {"num_format": "0.00", "border": 1}


def _write_table(
    worksheet,
    workbook,
    frame: pd.DataFrame,
    start_row: int,
    start_col: int,
    money_cols: tuple[str, ...] = ("revenue",),
    pct_cols: tuple[str, ...] = (),
) -> int:
    """Escreve um DataFrame como tabela estilizada; retorna a ultima linha usada."""
    header_fmt = workbook.add_format(_HEADER_FMT)
    money_fmt = workbook.add_format(_MONEY_FMT)
    pct_fmt = workbook.add_format(_PCT_FMT)
    int_fmt = workbook.add_format(_INT_FMT)
    text_fmt = workbook.add_format({"border": 1})

    for j, col in enumerate(frame.columns):
        worksheet.write(start_row, start_col + j, str(col), header_fmt)

    for i, (_, row) in enumerate(frame.iterrows(), start=1):
        for j, col in enumerate(frame.columns):
            value = row[col]
            if col in money_cols:
                fmt = money_fmt
            elif col in pct_cols:
                fmt = pct_fmt
            elif col in ("units", "order_count"):
                fmt = int_fmt
            else:
                fmt = text_fmt
            if pd.isna(value):
                worksheet.write_blank(start_row + i, start_col + j, None, fmt)
            else:
                worksheet.write(start_row + i, start_col + j, value, fmt)

    return start_row + len(frame)


def build_excel_report(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Constroi o dashboard Excel completo a partir do DataFrame limpo.

    Returns:
        Caminho do arquivo .xlsx gerado.
    """
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    summary = metrics.kpi_summary(frame)
    by_region = metrics.revenue_by_region(frame)
    by_category = metrics.revenue_by_category(frame)
    by_month = metrics.revenue_by_month(frame)
    mom = metrics.mom_growth(frame)
    mix = metrics.channel_mix(frame)

    with pd.ExcelWriter(out, engine="xlsxwriter") as writer:
        workbook = writer.book

        # --- Aba Summary -------------------------------------------------
        summary_ws = workbook.add_worksheet("Summary")
        writer.sheets["Summary"] = summary_ws
        summary_ws.set_column("A:A", 26)
        summary_ws.set_column("B:B", 18)
        summary_ws.set_column("D:E", 16)

        title_fmt = workbook.add_format(_TITLE_FMT)
        label_fmt = workbook.add_format(_KPI_LABEL_FMT)
        value_money_fmt = workbook.add_format(
            {**_KPI_VALUE_FMT, "num_format": "R$ #,##0.00"}
        )
        value_int_fmt = workbook.add_format({**_KPI_VALUE_FMT, "num_format": "#,##0"})

        summary_ws.write("A1", "Sales Analytics Dashboard", title_fmt)
        summary_ws.write(
            "A2",
            f"Gerado em {datetime.now():%Y-%m-%d %H:%M}",
            workbook.add_format({"italic": True, "font_color": "#888888"}),
        )

        kpis = [
            ("Receita Total", summary["total_revenue"], value_money_fmt),
            ("Ticket Medio (AOV)", summary["average_order_value"], value_money_fmt),
            ("Total de Pedidos", summary["order_count"], value_int_fmt),
            ("Unidades Vendidas", summary["total_units"], value_int_fmt),
            ("Regioes Ativas", summary["regions"], value_int_fmt),
            ("Categorias", summary["categories"], value_int_fmt),
        ]
        for i, (label, value, fmt) in enumerate(kpis, start=3):
            summary_ws.write(i, 0, label, label_fmt)
            summary_ws.write(i, 1, value, fmt)

        # Tabelas auxiliares (servem de fonte para os graficos), colocadas a direita.
        month_anchor = 3
        month_start = _write_table(
            summary_ws, workbook, by_month, start_row=month_anchor, start_col=4
        )
        cat_anchor = month_start + 3
        cat_end = _write_table(
            summary_ws, workbook, by_category, start_row=cat_anchor, start_col=4
        )

        # Grafico de colunas: receita por mes.
        col_chart = workbook.add_chart({"type": "column"})
        col_chart.add_series(
            {
                "name": "Receita por Mes",
                "categories": ["Summary", month_anchor + 1, 4, month_start, 4],
                "values": ["Summary", month_anchor + 1, 5, month_start, 5],
                "fill": {"color": "#1F4E78"},
            }
        )
        col_chart.set_title({"name": "Receita por Mes"})
        col_chart.set_x_axis({"name": "Mes"})
        col_chart.set_y_axis({"name": "Receita (R$)"})
        col_chart.set_legend({"none": True})
        col_chart.set_size({"width": 520, "height": 300})
        summary_ws.insert_chart("A11", col_chart)

        # Grafico de barras: receita por categoria.
        bar_chart = workbook.add_chart({"type": "bar"})
        bar_chart.add_series(
            {
                "name": "Receita por Categoria",
                "categories": ["Summary", cat_anchor + 1, 4, cat_end, 4],
                "values": ["Summary", cat_anchor + 1, 5, cat_end, 5],
                "fill": {"color": "#2E933C"},
            }
        )
        bar_chart.set_title({"name": "Receita por Categoria"})
        bar_chart.set_x_axis({"name": "Receita (R$)"})
        bar_chart.set_legend({"none": True})
        bar_chart.set_size({"width": 520, "height": 300})
        summary_ws.insert_chart("A28", bar_chart)

        # --- Abas de detalhe --------------------------------------------
        region_ws = workbook.add_worksheet("Por Regiao")
        writer.sheets["Por Regiao"] = region_ws
        region_ws.set_column("A:A", 18)
        region_ws.set_column("B:B", 16)
        _write_table(region_ws, workbook, by_region, start_row=0, start_col=0)

        cat_ws = workbook.add_worksheet("Por Categoria")
        writer.sheets["Por Categoria"] = cat_ws
        cat_ws.set_column("A:A", 18)
        cat_ws.set_column("B:B", 16)
        _write_table(cat_ws, workbook, by_category, start_row=0, start_col=0)

        channel_ws = workbook.add_worksheet("Mix de Canais")
        writer.sheets["Mix de Canais"] = channel_ws
        channel_ws.set_column("A:A", 18)
        channel_ws.set_column("B:C", 16)
        _write_table(
            channel_ws, workbook, mix, start_row=0, start_col=0, pct_cols=("share_pct",)
        )

        mom_ws = workbook.add_worksheet("MoM Growth")
        writer.sheets["MoM Growth"] = mom_ws
        mom_ws.set_column("A:A", 14)
        mom_ws.set_column("B:C", 16)
        _write_table(
            mom_ws, workbook, mom, start_row=0, start_col=0, pct_cols=("mom_growth_pct",)
        )

    return out
