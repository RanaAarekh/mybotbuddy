import feedparser

SOURCES = [
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://www.reuters.com/rssFeed/topNews",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "https://feeds.skynews.com/feeds/rss/world.xml",
    "https://www.theguardian.com/world/rss",
    "https://www.cnn.com/world/index.xml",
]

def fetch_headlines(limit: int = 15):
    items = []
    for src in SOURCES:
        try:
            f = feedparser.parse(src)
            for e in f.entries[:10]:
                items.append({
                    "id": e.get("id", e.get("link", "")),
                    "title": e.get("title", "Untitled"),
                    "url": e.get("link", ""),
                    "source": src.split("//")[-1].split("/")[0],
                    "published": getattr(e, "published", "") or getattr(e, "updated", ""),
                    "summary": getattr(e, "summary", None),
                })
        except Exception:
            continue
    # de-dupe by URL/title & trim
    seen = set(); out = []
    for it in items:
        key = it["url"] or it["title"]
        if key in seen: 
            continue
        seen.add(key); out.append(it)
    return out[:limit]
