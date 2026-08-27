from .base import BaseProvider, ProviderError
from .image import PexelsProvider, PollinationsProvider
from .llm import GeminiProvider, GroqProvider, OllamaProvider
from .tts import EdgeTTSProvider, ElevenLabsProvider, OpenAITTSProvider

_REGISTRY: dict[str, BaseProvider] = {
    p.name: p
    for p in [
        EdgeTTSProvider(),
        ElevenLabsProvider(),
        OpenAITTSProvider(),
        OllamaProvider(),
        GeminiProvider(),
        GroqProvider(),
        PollinationsProvider(),
        PexelsProvider(),
    ]
}


def get_provider(name: str) -> BaseProvider:
    return _REGISTRY[name]


__all__ = ["get_provider", "ProviderError", "BaseProvider"]
