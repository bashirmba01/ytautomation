from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select

from .config import BULK_KEYS
from .database import Base, SessionLocal, engine
from .models import ProviderKey
from .routes import channels, projects, providers

Base.metadata.create_all(bind=engine)


def seed_provider_keys() -> None:
    """Sync BULK_KEYS from config/.env into the provider_keys table."""
    db = SessionLocal()
    try:
        for provider, (capability, keys, priority) in BULK_KEYS.items():
            existing = db.scalar(
                select(func.count(ProviderKey.id)).where(
                    ProviderKey.provider == provider
                )
            )
            if existing and existing >= len(keys):
                continue
            for i, api_key in enumerate(keys):
                db.add(
                    ProviderKey(
                        provider=provider,
                        capability=capability,
                        api_key=api_key,
                        label=f"{provider}#{i + 1}",
                        priority=priority,
                    )
                )
        db.commit()
    finally:
        db.close()


seed_provider_keys()

app = FastAPI(
    title="YouTube Shorts Automation API",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(channels.router)
app.include_router(projects.router)
app.include_router(providers.router)


@app.get("/")
def root():
    return {
        "product": "YouTube Shorts Automation",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
