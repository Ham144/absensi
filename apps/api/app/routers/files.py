from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.models import Employee
from app.security import get_current_employee
from app.storage import selfie_path

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/{filename}")
def get_file(filename: str, _: Employee = Depends(get_current_employee)):
    path = selfie_path(filename)
    return FileResponse(path)
