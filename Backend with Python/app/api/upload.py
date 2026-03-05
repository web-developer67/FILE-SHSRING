from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from app.core.security import encrypt_bytes_and_wrap_key
from app.services.storage import save_encrypted_file
from app.db import crud
from datetime import datetime, timedelta
import secrets

router = APIRouter(prefix="/api")


@router.post("/upload")
async def upload(file: UploadFile = File(...), password: str | None = Form(None), expiry_hours: int = Form(24)):
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Empty file")

        print(f"📁 Uploading file: {file.filename}, size: {len(content)} bytes")
        
        ciphertext, nonce_b64, wrapped_key_b64, wrap_meta = encrypt_bytes_and_wrap_key(content, password)
        print(f"✅ Encryption OK")

        storage_path = save_encrypted_file(ciphertext, ext="enc")
        print(f"✅ File saved to: {storage_path}")

        f = crud.create_file(original_filename=file.filename, storage_path=storage_path, nonce_b64=nonce_b64, wrapped_key_b64=wrapped_key_b64, wrap_meta=wrap_meta, size=len(content))
        print(f"✅ Database record created, file_id={f.id}")

        token = secrets.token_urlsafe(16)
        expires_at = datetime.utcnow() + timedelta(hours=expiry_hours) if expiry_hours else None
        link = crud.create_sharelink(token=token, file_id=f.id, expires_at=expires_at, password_protected=bool(password))
        print(f"✅ Share link created, token={token}")

        return JSONResponse({
            "token": token,
            "download_url": f"/api/download/{token}",
            "expires_at": expires_at.isoformat() if expires_at else None,
            "password_protected": bool(password),
        })
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Upload error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
