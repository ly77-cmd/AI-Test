import os
import uuid
import aiofiles

from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Form, Depends
from typing import Optional

from app.api.auth import get_current_active_user
from app.models.user import User
from app.services.rag_service import rag_service
from app.utils.file_parser import DocumentParser

router = APIRouter()

UPLOAD_DIR = "uploads"
ALLOWED_TYPES = {
    'application/pdf': 'pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'word',
    'application/msword': 'word',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'excel',
    'text/plain': 'text',
    'text/markdown': 'text',
}
MAX_FILE_SIZE = 50 * 1024 * 1024


def _clear_upload_dir():
    if not os.path.isdir(UPLOAD_DIR):
        return

    for entry in os.listdir(UPLOAD_DIR):
        path = os.path.join(UPLOAD_DIR, entry)
        if os.path.isfile(path):
            os.remove(path)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型：{file.content_type}。支持 PDF、Word、Excel、TXT、Markdown。"
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过 50MB 限制")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_id = str(uuid.uuid4())
    ext = file.filename.rsplit('.', 1)[-1] if '.' in file.filename else 'bin'
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.{ext}")

    async with aiofiles.open(file_path, 'wb') as out_file:
        await out_file.write(content)

    file_type = ALLOWED_TYPES[file.content_type]

    try:
        full_text, chunks = DocumentParser.parse_for_rag(file_path, file_type)

        metadatas = [
            {
                'source': file.filename,
                'file_id': file_id,
                'type': file_type,
                'uploaded_by': str(current_user.id),
            }
            for _ in range(len(chunks))
        ]
        ids = [f"{file_id}_{i}" for i in range(len(chunks))]

        result = await rag_service.add_documents(chunks, metadatas, ids)

        return {
            "file_id": file_id,
            "filename": file.filename,
            "status": "parsed",
            "chunks_count": len(chunks),
            "char_count": len(full_text),
            "message": "文档已解析并写入知识库"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文档解析失败：{str(e)}")


@router.get("/knowledge-base")
async def list_knowledge_base(
    current_user: User = Depends(get_current_active_user),
):
    collection = rag_service.get_or_create_collection()
    docs = collection.get(include=['metadatas'])

    files = {}
    seen_files = set()
    for i, meta in enumerate(docs['metadatas']):
        source = meta.get('source', 'unknown')
        file_id = meta.get('file_id', 'unknown')
        if file_id not in seen_files:
            seen_files.add(file_id)
            files[file_id] = {
                "file_id": file_id,
                "filename": source,
                "type": meta.get('type', 'unknown'),
                "chunks_count": 1
            }
        else:
            files[file_id]["chunks_count"] += 1

    return {"files": list(files.values()), "total": len(files)}


@router.delete("/knowledge-base/{file_id}")
async def delete_from_knowledge_base(
    file_id: str,
    current_user: User = Depends(get_current_active_user),
):
    collection = rag_service.get_or_create_collection()
    result = collection.get(where={"file_id": file_id}, include=['documents'])

    if not result['ids']:
        raise HTTPException(status_code=404, detail="文档不存在")

    collection.delete(ids=result['ids'])
    return {"message": f"已删除 {len(result['ids'])} 个文档片段"}


@router.delete("/knowledge-base")
async def clear_knowledge_base(
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    collection = rag_service.get_or_create_collection()
    result = collection.get(include=['documents'])
    ids = result.get('ids', [])

    if ids:
        collection.delete(ids=ids)

    _clear_upload_dir()
    return {"message": f"知识库已清空，共删除 {len(ids)} 个文档片段"}


@router.post("/knowledge-base/search")
async def search_knowledge_base(
    query: str = Query(..., min_length=1),
    top_k: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_active_user),
):
    results = await rag_service.retrieve(query=query, top_k=top_k)
    return {"query": query, "results": results, "count": len(results)}
