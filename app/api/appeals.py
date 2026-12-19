from fastapi import APIRouter, HTTPException

from app.schemas.appeal import SubscriberAppeal
from app.services.appeal_storage import save_appeal

router = APIRouter(prefix="/appeals", tags=["appeals"])


@router.post("/")
async def create_appeal(appeal: SubscriberAppeal):
    try:
        filename = save_appeal(appeal)
    except OSError as err:
        raise HTTPException(status_code=500, detail=str(err)) from err
    return {"status": "ok", "file": filename}