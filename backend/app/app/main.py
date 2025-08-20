from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import chat, games, news

app = FastAPI(title="MyBotBuddy API")

# CORS for Angular dev on :4200 (and :4201 just in case)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "http://localhost:4201", "http://127.0.0.1:4201"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(games.router)
app.include_router(news.router)
app.include_router(chat.router)

@app.get("/")
async def root():
    return {"status": "ok"}
