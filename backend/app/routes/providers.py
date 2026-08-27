from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ProviderKey

router = APIRouter(prefix="/providers", tags=["Providers"])


@router.get("/keys")
def list_keys(db: Session = Depends(get_db)):
    keys = db.execute(
        select(ProviderKey).order_by(
            ProviderKey.capability, ProviderKey.priority, ProviderKey.id
        )
    ).scalars().all()

    return [
        {
            "id": k.id,
            "provider": k.provider,
            "capability": k.capability,
            "label": k.label,
            "priority": k.priority,
            "is_active": k.is_active,
            "requests_today": k.requests_today,
            "cooldown_until": k.cooldown_until,
            "last_error": k.last_error,
            "has_key": k.api_key is not None,
        }
        for k in keys
    ]


@router.post("/keys/{key_id}/toggle")
def toggle_key(key_id: int, db: Session = Depends(get_db)):
    key = db.get(ProviderKey, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Key not found.")

    key.is_active = not key.is_active
    db.commit()

    return {"id": key.id, "is_active": key.is_active}
