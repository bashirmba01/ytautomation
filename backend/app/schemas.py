from pydantic import BaseModel, ConfigDict, Field

from .models import ProjectStatus


class ChannelCreate(BaseModel):
    name: str
    niche: str

    shorts_per_day: int = Field(default=3, ge=1, le=3)
    target_duration: int = Field(default=30, ge=10, le=180)

    script_tone: str = "Engaging"
    visual_style: str = "Cinematic"
    voice_style: str = "Documentary"

    language: str = "en"
    voice_id: str = "en-US-GuyNeural"
    content_group: str = ""


class ChannelResponse(ChannelCreate):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    channel_id: int
    topic: str


class ProjectResponse(BaseModel):
    id: int
    channel_id: int
    topic: str
    status: ProjectStatus

    model_config = ConfigDict(from_attributes=True)
