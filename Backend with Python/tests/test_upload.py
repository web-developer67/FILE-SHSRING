import base64
import os
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_upload_no_master_key():
    # Ensure environment not set will raise error during startup when calling encrypt
    os.environ.pop("MASTER_KEY", None)
    # We can't start app without MASTER_KEY; this test ensures failing clearly.
    resp = client.post("/api/upload", files={"file": ("test.txt", b"hello")})
    assert resp.status_code in (500, 422)
