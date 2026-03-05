import os
from fastapi import FastAPI
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.upload import router as upload_router
from app.api.download import router as download_router
from app.db.database import init_db

app = FastAPI(title="SecureShare")

# allow CORS for front‑end clients (update origins as appropriate in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# serve static files (e.g., favicon)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# if a sibling `fronted` directory exists, serve it at root so the UI
# can be accessed from the same origin (avoids CORS and makes deployment simpler).
from pathlib import Path
frontend_dir = Path(__file__).resolve().parent.parent.parent / "fronted"
if frontend_dir.exists():
    # serve the UI under /frontend so that API prefixes are unaffected
    print(f"📁 Mounting frontend from: {frontend_dir}")
    app.mount("/frontend", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
else:
    print(f"⚠️ Frontend directory not found at: {frontend_dir}")

app.include_router(upload_router)
app.include_router(download_router)

@app.get("/")
async def root():
    return RedirectResponse("/docs")

@app.get("/favicon.ico")
async def favicon():
    return FileResponse("app/static/favicon.ico")

@app.on_event("startup")
def on_startup():
    init_db()
