from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class File(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    original_filename: str
    storage_path: str
    nonce_b64: str
    wrapped_key_b64: str
    wrap_meta: str  # JSON string
    size: int
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ShareLink(SQLModel, table=True):
    token: str = Field(primary_key=True)
    file_id: int
    password_protected: bool = False
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AccessLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    token: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    action: Optional[str] = None
    status: Optional[str] = None
