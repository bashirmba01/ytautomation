import asyncio
import io

import edge_tts
import httpx

from .base import BaseProvider, ProviderError, classify_http_error


class EdgeTTSProvider(BaseProvider):
    """Free Microsoft neural voices. No key, no hard quota -> carries daily volume."""

    name = "edge-tts"

    def generate(
        self,
        api_key: str | None = None,
        text: str = "",
        voice: str = "en-US-GuyNeural",
        **_,
    ) -> bytes:
        async def _run() -> bytes:
            buf = io.BytesIO()
            communicate = edge_tts.Communicate(text, voice)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    buf.write(chunk["data"])
            return buf.getvalue()

        try:
            return asyncio.run(_run())
        except Exception as e:
            raise ProviderError(f"edge-tts failed: {e}", kind="transient")


class ElevenLabsProvider(BaseProvider):
    name = "elevenlabs"

    def generate(
        self,
        api_key: str | None = None,
        text: str = "",
        voice: str = "21m00Tcm4TlvDq8ikWAM",
        **_,
    ) -> bytes:
        resp = httpx.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
            headers={"xi-api-key": api_key or ""},
            json={"text": text, "model_id": "eleven_multilingual_v2"},
            timeout=60,
        )
        if resp.status_code != 200:
            raise classify_http_error(resp.status_code, resp.text)
        return resp.content


class OpenAITTSProvider(BaseProvider):
    name = "openai-tts"

    def generate(
        self,
        api_key: str | None = None,
        text: str = "",
        voice: str = "onyx",
        **_,
    ) -> bytes:
        resp = httpx.post(
            "https://api.openai.com/v1/audio/speech",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": "tts-1-hd", "input": text, "voice": voice},
            timeout=60,
        )
        if resp.status_code != 200:
            raise classify_http_error(resp.status_code, resp.text)
        return resp.content
