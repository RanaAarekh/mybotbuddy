from pydantic import BaseModel
from typing import Optional

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    session_id: Optional[str] = None
    stream: bool = False
    # optional knobs
    model: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None

class ChatResponse(BaseModel):
    session_id: str
    reply: str

class GameListItem(BaseModel):
    id: str
    name: str
    description: str

class GameMove(BaseModel):
    game_id: str
    state: dict | None = None
    input: str

class GameState(BaseModel):
    game_id: str
    state: dict
    output: str
    done: bool = False

class NewsItem(BaseModel):
    id: str
    title: str
    url: str
    source: str
    published: str
    summary: Optional[str] = None
