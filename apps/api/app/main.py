from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import attendance, auth, files, offices

app = FastAPI(title="Absensi CSI", version="1.0.0")
origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if origins == ["*"] else origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(offices.router)
app.include_router(files.router)


@app.get("/health")
def health():
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    return {"ok": True}
