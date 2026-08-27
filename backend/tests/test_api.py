from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import ProviderKey
from app.services.failover import FailoverExecutor
from app.services.providers.base import ProviderError

client = TestClient(app)

CHANNEL_PAYLOAD = {
    "name": "Dark History",
    "niche": "Historical mysteries and unexplained events",
    "shorts_per_day": 3,
    "target_duration": 30,
    "script_tone": "Suspenseful documentary",
    "visual_style": "Dark cinematic realism",
    "voice_style": "Deep documentary",
}


def test_root_and_health():
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "healthy"


def test_channel_create_and_list():
    resp = client.post("/channels", json=CHANNEL_PAYLOAD)
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Dark History"
    assert data["is_active"] is True

    channels = client.get("/channels").json()
    assert len(channels) >= 1


def test_project_create():
    channel_id = client.get("/channels").json()[0]["id"]
    resp = client.post(
        "/projects",
        json={"channel_id": channel_id, "topic": "The lost colony of Roanoke"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "IDEA"


def test_provider_keys_seeded():
    keys = client.get("/providers/keys").json()
    providers = {k["provider"] for k in keys}
    # local/free providers are always seeded, even with no API keys in .env
    assert {"edge-tts", "ollama", "pollinations"} <= providers
    capabilities = {k["capability"] for k in keys}
    assert {"tts", "llm", "image"} <= capabilities


def test_failover_rotates_past_cooled_down_key():
    """A key in cooldown must be skipped automatically."""
    db = SessionLocal()
    try:
        cooled = ProviderKey(
            provider="gemini",
            capability="llm",
            api_key="fake-cooled-key",
            label="gemini#test-cooled",
            priority=1,
            cooldown_until=datetime.now() + timedelta(hours=1),
        )
        db.add(cooled)
        db.commit()

        executor = FailoverExecutor(db)
        healthy = executor._healthy_keys("llm")
        assert all(k.api_key != "fake-cooled-key" for k in healthy)
    finally:
        db.close()


def test_failover_all_failed_raises():
    """When every key errors, AllProvidersFailed is raised with details."""
    from app.services.failover import AllProvidersFailed

    db = SessionLocal()
    try:
        dead = ProviderKey(
            provider="gemini",
            capability="llm",
            api_key="fake-dead-key",
            label="gemini#test-dead",
            priority=1,
            cooldown_until=None,
        )
        db.add(dead)
        db.commit()

        executor = FailoverExecutor(db)

        class FakeProvider:
            def generate(self, api_key=None, **payload):
                raise ProviderError("HTTP 429: quota exhausted", kind="quota")

        import app.services.failover as failover_module

        original = failover_module.get_provider
        failover_module.get_provider = lambda name: FakeProvider()
        try:
            try:
                executor.run("llm", prompt="hi")
                raise AssertionError("should have raised")
            except AllProvidersFailed as e:
                assert "quota" in str(e)
        finally:
            failover_module.get_provider = original

        # the dead key must now be on cooldown until midnight
        db.refresh(dead)
        assert dead.cooldown_until is not None
        assert dead.last_error is not None
    finally:
        db.close()
