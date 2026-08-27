import os


def _split(env_name: str) -> list[str]:
    raw = os.getenv(env_name, "")
    return [k.strip() for k in raw.split(",") if k.strip()]


# Each entry: provider_name -> (capability, [api keys], priority)
# Lower priority number = tried earlier in the failover chain.
# Providers with [None] are local/free and need no key (effectively unlimited).
BULK_KEYS = {
    # --- Voice (TTS) ---
    "edge-tts": ("tts", [None], 0),
    "elevenlabs": ("tts", _split("ELEVENLABS_API_KEYS"), 10),
    "openai-tts": ("tts", _split("OPENAI_API_KEYS"), 20),

    # --- LLM (scripts, topics, hooks) ---
    "ollama": ("llm", [None], 0),
    "gemini": ("llm", _split("GEMINI_API_KEYS"), 5),
    "groq": ("llm", _split("GROQ_API_KEYS"), 6),
    "openrouter": ("llm", _split("OPENROUTER_API_KEYS"), 8),

    # --- Images ---
    "pollinations": ("image", [None], 0),
    "pexels": ("image", _split("PEXELS_API_KEYS"), 2),
    "gemini-image": ("image", _split("GEMINI_API_KEYS"), 5),
}

MAX_CHANNELS = int(os.getenv("MAX_CHANNELS", "4"))
MAX_SHORTS_PER_DAY = int(os.getenv("MAX_SHORTS_PER_DAY", "3"))
