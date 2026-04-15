import json
from pathlib import Path
from typing import Any

try:
    import openpyxl
except ImportError:
    openpyxl = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None


class TextSplitter:
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    SEPARATORS = ["\n\n", "\n", "。", ". ", " ", ""]

    @classmethod
    def split_text(cls, text: str) -> list[str]:
        if not text or not text.strip():
            return []

        chunks: list[str] = []
        current_chunk = ""

        for char in text:
            current_chunk += char
            if len(current_chunk) >= cls.CHUNK_SIZE:
                split_at = cls._find_best_split(current_chunk)
                if split_at > 0:
                    chunks.append(current_chunk[:split_at].strip())
                    remaining = current_chunk[split_at:]
                    overlap_start = max(0, len(remaining) - cls.CHUNK_OVERLAP)
                    current_chunk = remaining[overlap_start:]
                else:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return [chunk for chunk in chunks if chunk and len(chunk.strip()) > 10]

    @classmethod
    def _find_best_split(cls, text: str) -> int:
        search_start = max(0, len(text) - cls.CHUNK_OVERLAP * 2)
        for separator in cls.SEPARATORS:
            position = text.rfind(separator, search_start)
            if position > 0:
                return position + len(separator)
        return 0


def parse_excel(file_path: str | Path) -> list[dict[str, Any]]:
    if openpyxl is None:
        raise ImportError("openpyxl is required to parse Excel files")

    workbook = openpyxl.load_workbook(file_path, read_only=True)
    rows: list[dict[str, Any]] = []

    for sheet in workbook.worksheets:
        headers = [cell.value for cell in next(sheet.iter_rows(min_row=1))]
        for row in sheet.iter_rows(min_row=2):
            row_dict: dict[str, Any] = {}
            for index, cell in enumerate(row):
                if index < len(headers) and headers[index]:
                    row_dict[str(headers[index])] = cell.value
            if any(value for value in row_dict.values()):
                rows.append(row_dict)

    workbook.close()
    return rows


def parse_csv(file_path: str | Path) -> list[dict[str, Any]]:
    import csv

    rows: list[dict[str, Any]] = []
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(dict(row))
    return rows


def parse_json(file_path: str | Path) -> list[dict[str, Any]]:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return data
    return [data]


SUPPORTED_EXTENSIONS = {".xlsx", ".xls", ".csv", ".json"}


def parse_file(file_path: str | Path) -> list[dict[str, Any]]:
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        return parse_excel(path)
    if suffix == ".csv":
        return parse_csv(path)
    if suffix == ".json":
        return parse_json(path)
    raise ValueError(f"Unsupported file format: {suffix}")


class DocumentParser:
    @staticmethod
    def parse_pdf(file_path: str) -> tuple[str, list[str]]:
        full_text = ""

        if pdfplumber is not None:
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            full_text += text + "\n\n"
            except Exception:
                pass

        if not full_text and PyPDF2 is not None:
            try:
                with open(file_path, "rb") as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        text = page.extract_text()
                        if text:
                            full_text += text + "\n\n"
            except Exception:
                pass

        if not full_text:
            with open(file_path, "rb") as file:
                full_text = file.read().decode("utf-8", errors="ignore")

        return full_text, TextSplitter.split_text(full_text)

    @staticmethod
    def parse_word(file_path: str) -> tuple[str, list[str]]:
        from docx import Document as DocxDocument

        document = DocxDocument(file_path)
        paragraphs: list[str] = []

        for paragraph in document.paragraphs:
            style_name = paragraph.style.name if paragraph.style else ""
            if style_name.startswith("Heading"):
                level_text = style_name.replace("Heading ", "").replace(" ", "")
                try:
                    heading_level = int(level_text)
                except ValueError:
                    heading_level = 1
                paragraphs.append(f"\n{'#' * min(heading_level, 6)} {paragraph.text}\n")
            else:
                paragraphs.append(paragraph.text)

        for table in document.tables:
            paragraphs.append("\n### Table\n")
            for row_index, row in enumerate(table.rows):
                cells = [cell.text.strip() for cell in row.cells]
                if row_index == 0:
                    paragraphs.append("| " + " | ".join(cells) + " |")
                    paragraphs.append("| " + " | ".join(["---"] * len(cells)) + " |")
                else:
                    paragraphs.append("| " + " | ".join(cells) + " |")

        full_text = "\n".join(paragraphs)
        return full_text, TextSplitter.split_text(full_text)

    @staticmethod
    def parse_excel_text(file_path: str) -> tuple[str, list[str]]:
        if openpyxl is None:
            raise ImportError("openpyxl is required")

        workbook = openpyxl.load_workbook(file_path, read_only=True)
        all_text: list[str] = []

        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            all_text.append(f"\n## Sheet: {sheet_name}\n")
            for row in sheet.iter_rows(values_only=True):
                row_text = " | ".join(
                    [str(cell) if cell is not None else "" for cell in row]
                )
                if row_text.strip():
                    all_text.append(row_text)

        workbook.close()
        full_text = "\n".join(all_text)
        return full_text, TextSplitter.split_text(full_text)

    @staticmethod
    def parse_txt(file_path: str) -> tuple[str, list[str]]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            full_text = file.read()
        return full_text, TextSplitter.split_text(full_text)

    @staticmethod
    def parse_markdown(file_path: str) -> tuple[str, list[str]]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            full_text = file.read()
        return full_text, TextSplitter.split_text(full_text)

    @classmethod
    def parse_for_rag(
        cls, file_path: str, file_type: str | None = None
    ) -> tuple[str, list[str]]:
        if file_type is None:
            extension = file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""
            file_type = {
                "pdf": "pdf",
                "docx": "word",
                "doc": "word",
                "xlsx": "excel",
                "xls": "excel",
                "txt": "text",
                "md": "text",
                "markdown": "text",
            }.get(extension, "text")

        parser = {
            "pdf": cls.parse_pdf,
            "word": cls.parse_word,
            "excel": cls.parse_excel_text,
            "text": cls.parse_txt,
        }.get(file_type, cls.parse_txt)

        return parser(file_path)
