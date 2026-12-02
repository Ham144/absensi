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


@app.get("/health/db")
def health_db():
    from sqlalchemy import text

    from app.db import engine

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            offices = conn.execute(text("SELECT count(*) FROM absensi_offices")).scalar() or 0
            with_gps = conn.execute(
                text(
                    "SELECT count(*) FROM absensi_offices "
                    "WHERE latitude IS NOT NULL AND longitude IS NOT NULL"
                )
            ).scalar() or 0
            employees = conn.execute(text("SELECT count(*) FROM absensi_employees")).scalar() or 0
        return {
            "ok": True,
            "postgres": "up",
            "offices": int(offices),
            "offices_with_gps": int(with_gps),
            "employees": int(employees),
        }
    except OperationalError as exc:
        detail = str(exc.orig) if getattr(exc, "orig", None) else str(exc)
        status = "missing_database" if "does not exist" in detail else "down"
        return JSONResponse(
            status_code=503,
            content={"ok": False, "postgres": status, "detail": detail.split("\n")[0][:200]},
        )
