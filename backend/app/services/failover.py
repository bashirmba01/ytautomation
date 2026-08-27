from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ProviderKey
from .providers import get_provider
from .providers.base import ProviderError


def _now() -> datetime:
    """Naive local now. All cooldown values use this same clock, so comparisons stay consistent."""
    return datetime.now()


class AllProvidersFailed(Exception):
    pass


class FailoverExecutor:
    """
    Tries every healthy key for a capability in priority order.

    quota error     -> cooldown until provider reset (default: midnight), try next key
    transient error -> 5 minute cooldown, try next key
    fatal error     -> deactivate key (bad/revoked), try next key

    Usage:
        audio = FailoverExecutor(db).run("tts", text="...", voice="en-US-GuyNeural")
        script = FailoverExecutor(db).run("llm", prompt="...")
        image = FailoverExecutor(db).run("image", prompt="...")
    """

    def __init__(self, db: Session):
        self.db = db

    def _healthy_keys(self, capability: str) -> list[ProviderKey]:
        now = _now()
        today = date.today()

        keys = (
            self.db.execute(
                select(ProviderKey)
                .where(ProviderKey.capability == capability)
                .where(ProviderKey.is_active.is_(True))
                .order_by(ProviderKey.priority, ProviderKey.id)
            )
            .scalars()
            .all()
        )

        healthy = []
        for key in keys:
            # reset daily counter when the day changes
            if key.day_stamp != today:
                key.requests_today = 0
                key.day_stamp = today

            # skip keys still cooling down from a quota/transient error
            if key.cooldown_until and key.cooldown_until > now:
                continue

            healthy.append(key)

        self.db.commit()
        return healthy

    def run(self, capability: str, **payload):
        keys = self._healthy_keys(capability)
        errors: list[str] = []

        for key in keys:
            provider = get_provider(key.provider)
            try:
                result = provider.generate(api_key=key.api_key, **payload)
            except ProviderError as e:
                errors.append(f"{key.provider}: {e}")

                if e.kind == "quota":
                    key.cooldown_until = e.retry_at or self._midnight()
                elif e.kind == "transient":
                    key.cooldown_until = _now() + timedelta(minutes=5)
                elif e.kind == "fatal":
                    key.is_active = False

                key.last_error = str(e)[:500]
                self.db.commit()
                continue  # automatic rotation to the next key

            key.requests_today += 1
            key.last_error = None
            self.db.commit()
            return result

        raise AllProvidersFailed(
            f"All {capability} providers exhausted: " + " | ".join(errors)
        )

    @staticmethod
    def _midnight() -> datetime:
        tomorrow = date.today() + timedelta(days=1)
        return datetime.combine(tomorrow, datetime.min.time())
