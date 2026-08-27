from datetime import datetime


class ProviderError(Exception):
    """kind: "quota" (cooldown to reset) | "transient" (short cooldown) | "fatal" (disable key)."""

    def __init__(
        self,
        message: str,
        kind: str = "transient",
        retry_at: datetime | None = None,
    ):
        super().__init__(message)
        self.kind = kind
        self.retry_at = retry_at


class BaseProvider:
    name: str = "base"

    def generate(self, api_key: str | None = None, **payload):
        raise NotImplementedError


def classify_http_error(status: int, body: str) -> ProviderError:
    lowered = body.lower()
    if status == 429 or "quota" in lowered or "rate limit" in lowered:
        return ProviderError(f"HTTP {status}: quota exhausted", kind="quota")
    if status in (401, 403):
        return ProviderError(f"HTTP {status}: invalid key", kind="fatal")
    return ProviderError(f"HTTP {status}", kind="transient")
