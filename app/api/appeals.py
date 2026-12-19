from fastapi import APIRouter, Depends, HTTPException

from app.api.deps_auth import get_current_user
from app.schemas.appeal import SubscriberAppeal
from app.services.appeal_storage import save_appeal

router = APIRouter(
    prefix="/appeals",
    tags=["appeals"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/")
async def create_appeal(appeal: SubscriberAppeal):
    try:
        filename = save_appeal(appeal)
    except OSError as err:
        raise HTTPException(status_code=500, detail=str(err)) from err
    return {"status": "ok", "file": filename}