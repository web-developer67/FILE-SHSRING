from fastapi import APIRouter, HTTPException, Request, Query
from fastapi.responses import Response
from datetime import datetime
import json
import os

from app.db import crud
from app.core.security import unwrap_key_and_decrypt

router = APIRouter(prefix="/api")


@router.get("/download/{token}")
async def download(token: str, request: Request, password: str | None = Query(None)):
    link = crud.get_sharelink(token)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    if link.expires_at and link.expires_at < datetime.utcnow():
        crud.create_access_log(token=token, ip=request.client.host if request.client else None, user_agent=request.headers.get("user-agent"), action="download", status="expired")
        raise HTTPException(status_code=410, detail="Link expired")

    f = crud.get_file(link.file_id)
    if not f:
        raise HTTPException(status_code=404, detail="File not found")

    if not os.path.exists(f.storage_path):
        raise HTTPException(status_code=404, detail="Stored file not found")

    ciphertext = b""
    with open(f.storage_path, "rb") as fh:
        ciphertext = fh.read()

    wrap_meta = json.loads(f.wrap_meta)

    try:
        plaintext = unwrap_key_and_decrypt(ciphertext, f.nonce_b64, f.wrapped_key_b64, wrap_meta, password)
    except ValueError as e:
        crud.create_access_log(token=token, ip=request.client.host if request.client else None, user_agent=request.headers.get("user-agent"), action="download", status="failed")
        raise HTTPException(status_code=403, detail=str(e))

    crud.create_access_log(token=token, ip=request.client.host if request.client else None, user_agent=request.headers.get("user-agent"), action="download", status="success")

    headers = {"Content-Disposition": f'attachment; filename="{f.original_filename}"'}
    return Response(content=plaintext, media_type="application/octet-stream", headers=headers)
