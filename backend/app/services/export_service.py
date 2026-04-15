import csv
from io import BytesIO, StringIO


class ExportService:
    @staticmethod
    async def export_to_excel(data: list[dict], columns: list, title: str = "") -> BytesIO:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = title or "Sheet1"

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="409EFF", end_color="409EFF", fill_type="solid")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for col_index, column in enumerate(columns, 1):
            cell = worksheet.cell(row=1, column=col_index, value=column["name"])
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
            cell.border = thin_border
            col_letter = chr(64 + col_index) if col_index <= 26 else f"A{chr(64 + col_index - 26)}"
            worksheet.column_dimensions[col_letter].width = column.get("width", 15)

        for row_index, row in enumerate(data, 2):
            for col_index, column in enumerate(columns, 1):
                cell = worksheet.cell(row=row_index, column=col_index, value=row.get(column["field"], ""))
                cell.border = thin_border
                cell.alignment = Alignment(wrap_text=True, vertical="top")

        output = BytesIO()
        workbook.save(output)
        return output

    @staticmethod
    def export_to_csv(data: list[dict], columns: list, _title: str = "") -> str:
        output = StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=[column["field"] for column in columns],
            extrasaction="ignore",
        )
        writer.writerow({column["field"]: column["name"] for column in columns})
        writer.writerows(data)
        return "\ufeff" + output.getvalue()

    @staticmethod
    async def export_to_word(data: list[dict], columns: list, title: str = "") -> BytesIO:
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        document = Document()

        if title:
            heading = document.add_heading(title, level=0)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        table = document.add_table(rows=1, cols=len(columns))
        table.style = "Table Grid"

        header_cells = table.rows[0].cells
        for index, column in enumerate(columns):
            header_cells[index].text = column["name"]
            for paragraph in header_cells[index].paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True

        for row in data:
            row_cells = table.add_row().cells
            for index, column in enumerate(columns):
                row_cells[index].text = str(row.get(column["field"], ""))

        output = BytesIO()
        document.save(output)
        return output

    @staticmethod
    def export_to_html(data: list[dict], columns: list, title: str = "") -> str:
        headers = "".join(f"<th>{column['name']}</th>" for column in columns)
        rows = "".join(
            "<tr>"
            + "".join(f"<td>{row.get(column['field'], '')}</td>" for column in columns)
            + "</tr>"
            for row in data
        )

        return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; }}
    h1 {{ text-align: center; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background: #409EFF; color: white; }}
  </style>
</head>
<body>
  <h1>{title}</h1>
  <table>
    <tr>{headers}</tr>
    {rows}
  </table>
</body>
</html>"""

    @staticmethod
    async def export_to_pdf(html_content: str) -> BytesIO:
        del html_content
        raise NotImplementedError("PDF export requires extra renderer support.")
