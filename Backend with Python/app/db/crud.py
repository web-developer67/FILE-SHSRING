from app.db.models import File, ShareLink
from app.db.database import get_session
import json


def create_file(*, original_filename: str, storage_path: str, nonce_b64: str, wrapped_key_b64: str, wrap_meta: dict, size: int) -> File:
    with get_session() as s:
        f = File(original_filename=original_filename, storage_path=storage_path, nonce_b64=nonce_b64, wrapped_key_b64=wrapped_key_b64, wrap_meta=json.dumps(wrap_meta), size=size)
        s.add(f)
        s.commit()
        s.refresh(f)
        return f


def create_sharelink(*, token: str, file_id: int, expires_at, password_protected: bool):
    with get_session() as s:
        link = ShareLink(token=token, file_id=file_id, expires_at=expires_at, password_protected=password_protected)
        s.add(link)
        s.commit()
        s.refresh(link)
        return link


def get_sharelink(token: str):
    with get_session() as s:
        return s.get(ShareLink, token)


def get_file(file_id: int):
    with get_session() as s:
        return s.get(File, file_id)


def create_access_log(*, token: str, ip: str | None, user_agent: str | None, action: str, status: str):
    from app.db.models import AccessLog
    with get_session() as s:
        log = AccessLog(token=token, ip=ip, user_agent=user_agent, action=action, status=status)
        s.add(log)
        s.commit()
        s.refresh(log)
        return log
