import os
import base64
import secrets
from typing import Tuple, Dict
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from fastapi import HTTPException

from app.core.settings import get_settings


def _decode_master_key() -> bytes:
    settings = get_settings()
    if not settings.master_key:
        raise HTTPException(status_code=500, detail="MASTER_KEY is not set in environment")
    try:
        return base64.urlsafe_b64decode(settings.master_key)
    except Exception:
        raise HTTPException(status_code=500, detail="MASTER_KEY is not a valid base64 urlsafe-encoded key")


def _derive_key_from_password(password: str, salt: bytes) -> bytes:
    kdf = Scrypt(salt=salt, length=32, n=2 ** 14, r=8, p=1)
    return kdf.derive(password.encode())


def encrypt_bytes_and_wrap_key(plaintext: bytes, password: str | None = None) -> Tuple[bytes, str, str, Dict]:
    """Encrypt plaintext with a per-file AES-256-GCM key and wrap that key.

    Returns: (ciphertext, nonce_b64, wrapped_key_b64, wrap_meta)
    wrap_meta contains method and parameters (salt or wrap_nonce)
    """
    # per-file key
    file_key = AESGCM.generate_key(bit_length=256)

    # encrypt file
    file_nonce = secrets.token_bytes(12)
    aesgcm = AESGCM(file_key)
    ciphertext = aesgcm.encrypt(file_nonce, plaintext, None)

    # wrap file_key
    if password:
        salt = secrets.token_bytes(16)
        derived = _derive_key_from_password(password, salt)
        wrap_nonce = secrets.token_bytes(12)
        wrapper = AESGCM(derived)
        wrapped_key = wrapper.encrypt(wrap_nonce, file_key, None)
        wrap_meta = {
            "method": "password",
            "salt": base64.b64encode(salt).decode(),
            "wrap_nonce": base64.b64encode(wrap_nonce).decode(),
        }
    else:
        master_key = _decode_master_key()
        wrap_nonce = secrets.token_bytes(12)
        wrapper = AESGCM(master_key)
        wrapped_key = wrapper.encrypt(wrap_nonce, file_key, None)
        wrap_meta = {"method": "master", "wrap_nonce": base64.b64encode(wrap_nonce).decode()}

    return (
        ciphertext,
        base64.b64encode(file_nonce).decode(),
        base64.b64encode(wrapped_key).decode(),
        wrap_meta,
    )


def unwrap_key_and_decrypt(ciphertext: bytes, nonce_b64: str, wrapped_key_b64: str, wrap_meta: dict, password: str | None = None) -> bytes:
    """Unwraps the file key (using master key or password-derived key) and decrypts the ciphertext."""
    file_nonce = base64.b64decode(nonce_b64)
    wrapped_key = base64.b64decode(wrapped_key_b64)

    method = wrap_meta.get("method")
    if method == "password":
        if not password:
            raise ValueError("Password is required to unwrap this file key")
        salt = base64.b64decode(wrap_meta["salt"])
        wrap_nonce = base64.b64decode(wrap_meta["wrap_nonce"])
        derived = _derive_key_from_password(password, salt)
        wrapper = AESGCM(derived)
    elif method == "master":
        wrap_nonce = base64.b64decode(wrap_meta["wrap_nonce"])
        master_key = _decode_master_key()
        wrapper = AESGCM(master_key)
    else:
        raise ValueError("Unknown key wrap method")

    try:
        file_key = wrapper.decrypt(wrap_nonce, wrapped_key, None)
    except Exception as e:
        raise ValueError("Key unwrap failed or invalid password") from e

    try:
        aesgcm = AESGCM(file_key)
        plaintext = aesgcm.decrypt(file_nonce, ciphertext, None)
    except Exception as e:
        raise ValueError("File decryption failed or ciphertext corrupted") from e

    return plaintext
