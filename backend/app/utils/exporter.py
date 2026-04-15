from pathlib import Path
from typing import Any

try:
    from docx import Document
except ImportError:
    Document = None

try:
    import openpyxl
except ImportError:
    openpyxl = None


def export_to_excel(data: list[dict[str, Any]], output_path: str | Path) -> None:
    if openpyxl is None:
        raise ImportError("openpyxl is required for Excel export")
    if not data:
        raise ValueError("No data to export")
    wb = openpyxl.Workbook()
    ws = wb.active
    headers = list(data[0].keys())
    ws.append(headers)
    for row in data:
        ws.append([row.get(h, "") for h in headers])
    wb.save(output_path)


def export_to_csv(data: list[dict[str, Any]], output_path: str | Path) -> None:
    import csv

    if not data:
        raise ValueError("No data to export")
    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)


def export_to_docx(
    data: list[dict[str, Any]],
    output_path: str | Path,
    title: str = "Export Report",
) -> None:
    if Document is None:
        raise ImportError("python-docx is required for DOCX export")
    doc = Document()
    doc.add_heading(title, level=1)
    table = doc.add_table(rows=1, cols=len(data[0]))
    table.style = "Table Grid"
    headers = list(data[0].keys())
    header_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        header_cells[i].text = h
    for row_data in data:
        row_cells = table.add_row().cells
        for i, h in enumerate(headers):
            row_cells[i].text = str(row_data.get(h, ""))
    doc.save(output_path)
