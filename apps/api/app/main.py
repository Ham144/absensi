from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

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

@app.exception_handler(OperationalError)
def postgres_down(_: Request, exc: OperationalError):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Postgres tidak bisa dihubungi (192.168.169.12:5432). Cluster 14-main down."
        },
    )


app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(offices.router)
app.include_router(files.router)


@app.get("/health")
def health():
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    return {"ok": True}
