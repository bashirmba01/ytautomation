from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import MAX_CHANNELS
from ..database import get_db
from ..models import Channel
from ..schemas import ChannelCreate, ChannelResponse

router = APIRouter(prefix="/channels", tags=["Channels"])


@router.get("", response_model=list[ChannelResponse])
def get_channels(db: Session = Depends(get_db)):
    result = db.execute(select(Channel))
    return result.scalars().all()


@router.post("", response_model=ChannelResponse)
def create_channel(
    channel: ChannelCreate,
    db: Session = Depends(get_db),
):
    channel_count = db.scalar(select(func.count(Channel.id)))

    if channel_count >= MAX_CHANNELS:
        raise HTTPException(
            status_code=400,
            detail=f"This deployment allows maximum {MAX_CHANNELS} channels.",
        )

    new_channel = Channel(**channel.model_dump())

    db.add(new_channel)
    db.commit()
    db.refresh(new_channel)

    return new_channel


@router.post("/{channel_id}/toggle", response_model=ChannelResponse)
def toggle_channel(channel_id: int, db: Session = Depends(get_db)):
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found.")

    channel.is_active = not channel.is_active
    db.commit()
    db.refresh(channel)

    return channel
