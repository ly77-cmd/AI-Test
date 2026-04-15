from io import BytesIO
import inspect

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.api.auth import get_current_active_user
from app.models.user import User
from app.services.export_service import ExportService


class ExportColumn(BaseModel):
    name: str = Field(..., description="Column label")
    field: str = Field(..., description="Source field")
    width: int = Field(15, description="Column width")


class ExportRequest(BaseModel):
    format: str = Field(..., pattern="^(excel|csv|word|html)$")
    rows: list[dict] = Field(default_factory=list)
    columns: list[ExportColumn] = Field(default_factory=list)
    title: str = Field(default="export")


router = APIRouter()


@router.post("/export")
async def export_documents(
    data: ExportRequest = Body(...),
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    service = ExportService()
    columns = [column.model_dump() for column in data.columns]

    exporters = {
        "excel": service.export_to_excel,
        "csv": service.export_to_csv,
        "word": service.export_to_word,
        "html": service.export_to_html,
    }
    if data.format not in exporters:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {data.format}")

    result = exporters[data.format](data.rows, columns, data.title)
    if inspect.isawaitable(result):
        result = await result
    if isinstance(result, str):
        payload = result.encode("utf-8")
    elif isinstance(result, BytesIO):
        payload = result.getvalue()
    else:
        payload = bytes(result)

    content_type_map = {
        "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "word": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "csv": "text/csv; charset=utf-8",
        "html": "text/html; charset=utf-8",
    }
    extension_map = {
        "excel": ".xlsx",
        "word": ".docx",
        "csv": ".csv",
        "html": ".html",
    }

    filename = f"{data.title or 'export'}{extension_map[data.format]}"
    return StreamingResponse(
        iter([payload]),
        media_type=content_type_map[data.format],
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
