import json
import uuid
from pathlib import Path

from app.schemas.appeal import SubscriberAppeal, default_storage_dir


def save_appeal(appeal: SubscriberAppeal, folder: Path | None = None) -> str:
    target_dir = folder or default_storage_dir()
    file_id = uuid.uuid4().hex[:12]
    path = target_dir / f"appeal_{file_id}.json"
    with path.open("w", encoding="utf-8") as fh:
        json.dump(appeal.to_storage_dict(), fh, ensure_ascii=False, indent=2)
    return path.name