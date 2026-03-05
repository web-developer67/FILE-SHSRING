import os
import uuid
from app.core.settings import get_settings


def ensure_upload_dir():
    os.makedirs(get_settings().upload_dir, exist_ok=True)


def save_encrypted_file(content: bytes, ext: str = "bin") -> str:
    ensure_upload_dir()
    fname = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(get_settings().upload_dir, fname)
    with open(path, "wb") as f:
        f.write(content)
    return path
