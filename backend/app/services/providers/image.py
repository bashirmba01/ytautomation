import urllib.parse

import httpx

from .base import BaseProvider, ProviderError, classify_http_error


class PollinationsProvider(BaseProvider):
    """Free AI image generation. No key required."""

    name = "pollinations"

    def generate(
        self,
        api_key: str | None = None,
        prompt: str = "",
        width: int = 1080,
        height: int = 1920,
        **_,
    ) -> bytes:
        encoded = urllib.parse.quote(prompt)
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width={width}&height={height}&nologo=true"
        )
        try:
            resp = httpx.get(url, timeout=120)
            resp.raise_for_status()
            return resp.content
        except Exception as e:
            raise ProviderError(f"pollinations: {e}", kind="transient")


class PexelsProvider(BaseProvider):
    """Free stock photos/videos. 200 requests/hour per key."""

    name = "pexels"

    def generate(
        self,
        api_key: str | None = None,
        prompt: str = "",
        **_,
    ) -> dict:
        resp = httpx.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": api_key or ""},
            params={
                "query": prompt,
                "per_page": 5,
                "orientation": "portrait",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise classify_http_error(resp.status_code, resp.text)
        photos = resp.json().get("photos", [])
        if not photos:
            raise ProviderError("pexels: no results", kind="transient")
        return {"urls": [p["src"]["large2x"] for p in photos]}
