import os
import base64
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def setup_master_key_in_env():
    key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    os.environ["MASTER_KEY"] = key


def test_upload_and_download_no_password(tmp_path):
    setup_master_key_in_env()
    resp = client.post("/api/upload", files={"file": ("hello.txt", b"hello world")})
    assert resp.status_code == 200
    data = resp.json()
    token = data["token"]

    # download
    r = client.get(f"/api/download/{token}")
    assert r.status_code == 200
    assert r.content == b"hello world"


def test_upload_and_download_with_password():
    setup_master_key_in_env()
    resp = client.post("/api/upload", files={"file": ("secret.txt", b"topsecret")}, data={"password": "mypassword"})
    assert resp.status_code == 200
    data = resp.json()
    token = data["token"]

    r_fail = client.get(f"/api/download/{token}")
    assert r_fail.status_code == 403

    r_ok = client.get(f"/api/download/{token}?password=mypassword")
    assert r_ok.status_code == 200
    assert r_ok.content == b"topsecret"
