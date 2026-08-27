import enum
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class ProjectStatus(str, enum.Enum):
    IDEA = "IDEA"
    RESEARCHING = "RESEARCHING"
    SCRIPTING = "SCRIPTING"
    SCRIPT_READY = "SCRIPT_READY"
    PLANNING_SCENES = "PLANNING_SCENES"
    GENERATING_IMAGES = "GENERATING_IMAGES"
    GENERATING_VOICE = "GENERATING_VOICE"
    CREATING_MOTION = "CREATING_MOTION"
    RENDERING = "RENDERING"
    QA_CHECK = "QA_CHECK"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVED = "APPROVED"
    SCHEDULED = "SCHEDULED"
    PUBLISHED = "PUBLISHED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class Channel(Base):
    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    niche: Mapped[str] = mapped_column(String(200))

    shorts_per_day: Mapped[int] = mapped_column(Integer, default=3)
    target_duration: Mapped[int] = mapped_column(Integer, default=30)

    script_tone: Mapped[str] = mapped_column(String(100), default="Engaging")
    visual_style: Mapped[str] = mapped_column(String(100), default="Cinematic")
    voice_style: Mapped[str] = mapped_column(String(100), default="Documentary")

    # Multi-channel management
    language: Mapped[str] = mapped_column(String(10), default="en")
    voice_id: Mapped[str] = mapped_column(String(100), default="en-US-GuyNeural")
    content_group: Mapped[str] = mapped_column(String(50), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    projects = relationship("VideoProject", back_populates="channel")


class VideoProject(Base):
    __tablename__ = "video_projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"))
    topic: Mapped[str] = mapped_column(String(300))

    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus),
        default=ProjectStatus.IDEA,
    )

    channel = relationship("Channel", back_populates="projects")


class ProviderKey(Base):
    """One row per API key (or per local provider) with quota/cooldown state."""
    __tablename__ = "provider_keys"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    provider: Mapped[str] = mapped_column(String(50))      # "gemini"
    capability: Mapped[str] = mapped_column(String(20))    # tts|llm|image|video
    api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    label: Mapped[str] = mapped_column(String(50), default="")
    priority: Mapped[int] = mapped_column(Integer, default=10)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    cooldown_until: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    requests_today: Mapped[int] = mapped_column(Integer, default=0)
    day_stamp: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
