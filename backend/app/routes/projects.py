from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Channel, VideoProject
from ..schemas import ProjectCreate, ProjectResponse

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=list[ProjectResponse])
def get_projects(db: Session = Depends(get_db)):
    result = db.execute(select(VideoProject))
    return result.scalars().all()


@router.post("", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
):
    channel = db.get(Channel, project.channel_id)

    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found.")

    new_project = VideoProject(
        channel_id=project.channel_id,
        topic=project.topic,
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project
