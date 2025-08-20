from fastapi import APIRouter
from ..models.schemas import NewsItem
from ..services.news import fetch_headlines

router = APIRouter(prefix="/api", tags=["news"])

@router.get("/news/today", response_model=list[NewsItem])
async def today():
    items = fetch_headlines(limit=15)
    if not items:
        items = [NewsItem(id="stub", title="(No feeds available)", url="#", source="", published="", summary=None)]
    return items
