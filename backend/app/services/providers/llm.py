import httpx

from .base import BaseProvider, ProviderError, classify_http_error


class OllamaProvider(BaseProvider):
    """Local LLM. Free and unlimited once Ollama is installed."""

    name = "ollama"

    def generate(
        self,
        api_key: str | None = None,
        prompt: str = "",
        model: str = "qwen2.5:7b",
        **_,
    ) -> str:
        try:
            resp = httpx.post(
                "http://localhost:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=180,
            )
            resp.raise_for_status()
            return resp.json()["response"]
        except Exception as e:
            raise ProviderError(f"ollama: {e}", kind="transient")


class GeminiProvider(BaseProvider):
    """Google AI Studio free tier. Rotate multiple project keys to multiply quota."""

    name = "gemini"

    def generate(
        self,
        api_key: str | None = None,
        prompt: str = "",
        model: str = "gemini-2.5-flash",
        **_,
    ) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={api_key}"
        )
        resp = httpx.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=60,
        )
        if resp.status_code != 200:
            raise classify_http_error(resp.status_code, resp.text)
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


class GroqProvider(BaseProvider):
    name = "groq"

    def generate(
        self,
        api_key: str | None = None,
        prompt: str = "",
        model: str = "llama-3.3-70b-versatile",
        **_,
    ) -> str:
        resp = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=60,
        )
        if resp.status_code != 200:
            raise classify_http_error(resp.status_code, resp.text)
        return resp.json()["choices"][0]["message"]["content"]
