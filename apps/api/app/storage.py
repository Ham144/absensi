from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.config import settings

ALLOWED = {"image/jpeg", "image/jpg", "image/png", "image/webp"}


def save_selfie(upload: UploadFile, username: str, direction: str) -> str:
    if upload.content_type not in ALLOWED:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "selfie harus jpeg/png/webp")
    root = Path(settings.upload_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    ext = Path(upload.filename or "selfie.jpg").suffix.lower() or ".jpg"
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    name = f"{username}_{direction}_{uuid4().hex}{ext}"
    dest = root / name
    dest.write_bytes(upload.file.read())
    return name


def selfie_path(filename: str) -> Path:
    root = Path(settings.upload_dir).resolve()
    path = (root / filename).resolve()
    if root not in path.parents and path != root:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "path tidak valid")
    if not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "file tidak ada")
    return path
