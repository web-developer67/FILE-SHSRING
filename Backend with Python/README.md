# SecureShare (FastAPI backend)

This is a minimal scaffold for the SecureShare backend (FastAPI) with an upload endpoint that encrypts files using AES-256-GCM and generates time-limited share links.

Quick start:

1. Copy `.env.example` to `.env` and set `MASTER_KEY` (base64 urlsafe 32 bytes) and optionally `DATABASE_URL` and `UPLOAD_DIR`.

2. Install dependencies:

   pip install -r requirements.txt

3. Run:

   

Upload endpoint:
- POST /api/upload
  - form fields: file (multipart/form-data), password (optional), expiry_hours (optional)
  - returns: token and download_url

Download endpoint:
- GET /api/download/{token}
  - optional query parameter `password` when the link is password‑protected
  - triggers file download with original filename in `Content-Disposition` header

Frontend integration:
- A simple static frontend is included under the `fronted/` folder. It uses JavaScript to
  POST to `/api/upload` and to redirect users to `/api/download` via a small verify page.
  The backend allows CORS so the UI can be hosted on another origin during development.
  You can also mount the folder on the API server by accessing `/frontend` if the path
  exists; requests will then look like `http://<host>/frontend/pages/upload.html`.
  Serve the HTML files from any static server or open them in a browser and configure
  `fetch` base URL if necessary.

Notes:
- The server must have `MASTER_KEY` in environment. Use a secure secret management approach in production.
uvicorn app.main:app --reload