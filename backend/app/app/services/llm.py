import os
import httpx

# Defaults (overridable via env)
OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("MODEL", "qwen2:0.5b")
DEFAULT_NUM_PREDICT = int(os.getenv("NUM_PREDICT", "128"))
DEFAULT_TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

async def chat_completion(
    messages: list[dict],
    model: str | None = None,
    num_predict: int | None = None,
    temperature: float | None = None,
) -> str:
    sys_hint = "system: Be brief and direct. Use short answers unless asked otherwise."
    prompt = sys_hint + "\n" + "\n".join(f"{m['role']}: {m['content']}" for m in messages)

    payload = {
        "model": model or DEFAULT_MODEL,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "5m",
        "options": {
            "num_predict": DEFAULT_NUM_PREDICT if num_predict is None else num_predict,
            "temperature": DEFAULT_TEMPERATURE if temperature is None else temperature,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(f"{OLLAMA_BASE}/api/generate", json=payload)
            r.raise_for_status()
            data = r.json()
            return data.get("response", "")
    except httpx.HTTPStatusError as e:
        # propagate Ollama's body so you see "model not found" etc.
        body = e.response.text
        raise RuntimeError(f"Ollama HTTP {e.response.status_code}: {body}") from e
    except httpx.RequestError as e:
        raise RuntimeError(f"Ollama connection error: {e}") from e
