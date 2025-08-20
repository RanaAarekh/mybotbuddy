from fastapi import APIRouter, Query, HTTPException
from uuid import uuid4
from ..models.schemas import ChatRequest, ChatResponse
from ..services.llm import chat_completion
from sse_starlette.sse import EventSourceResponse
import httpx, json, base64, os

router = APIRouter(prefix="/api", tags=["chat"])

DEFAULT_MODEL = os.getenv("MODEL", "qwen2:0.5b")
OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_NUM_PREDICT = int(os.getenv("NUM_PREDICT", "128"))
DEFAULT_TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid4())
    try:
        reply = await chat_completion(
            [m.model_dump() for m in req.messages],
            model=req.model or DEFAULT_MODEL,
            num_predict=req.max_tokens or DEFAULT_NUM_PREDICT,
            temperature=req.temperature if req.temperature is not None else DEFAULT_TEMPERATURE,
        )
    except Exception as e:
        # return a readable error to the client instead of a generic 500
        raise HTTPException(status_code=502, detail=str(e))
    return {"session_id": session_id, "reply": reply}

@router.get("/chat/stream")
async def chat_stream(
    q: str = Query(..., description="base64(JSON) with {messages: ChatMessage[]}"),
    model: str | None = Query(None),
    max_tokens: int | None = Query(None),
    temperature: float | None = Query(None),
):
    data = json.loads(base64.b64decode(q).decode("utf-8"))
    messages = data["messages"]

    sys_hint = "system: Be brief and direct. Use short answers unless asked otherwise."
    prompt = sys_hint + "\n" + "\n".join(f"{m['role']}: {m['content']}" for m in messages)

    options = {
        "num_predict": max_tokens if max_tokens is not None else DEFAULT_NUM_PREDICT,
        "temperature": DEFAULT_TEMPERATURE if temperature is None else temperature,
    }

    payload = {
        "model": model or DEFAULT_MODEL,
        "prompt": prompt,
        "stream": True,
        "options": options,
        "keep_alive": "5m",
    }

    async def eventgen():
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", f"{OLLAMA_BASE}/api/generate", json=payload) as r:
                    async for line in r.aiter_lines():
                        if not line:
                            continue
                        try:
                            obj = json.loads(line)
                            chunk = obj.get("response", "")
                            if chunk:
                                yield {"data": chunk}
                            if obj.get("done"):
                                break
                        except Exception:
                            continue
        except Exception as e:
            yield {"data": f"[STREAM ERROR] {e}"}
        yield {"data": "[[END]]"}

    return EventSourceResponse(eventgen(), headers={"Cache-Control": "no-cache"})
