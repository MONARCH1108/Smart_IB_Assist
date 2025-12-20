import os
import requests
from datetime import datetime, timedelta, timezone
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

# -------------------------------------------------
# Utilities
# -------------------------------------------------
def _to_utc(dt_str: str) -> datetime | None:
    try:
        return datetime.fromisoformat(dt_str.replace("Z", "+00:00")).astimezone(timezone.utc)
    except Exception:
        return None


def _dedupe_articles(articles: List[Dict]) -> List[Dict]:
    seen = set()
    deduped = []
    for a in articles:
        url = a.get("url")
        if url and url not in seen:
            seen.add(url)
            deduped.append(a)
    return deduped


# -------------------------------------------------
# NewsAPI Collector
# -------------------------------------------------
def _fetch_newsapi(company_name: str, days: int, limit: int) -> List[Dict]:
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return []

    url = "https://newsapi.org/v2/everything"
    from_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")

    params = {
        "q": company_name,
        "from": from_date,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": min(limit, 100),
        "apiKey": api_key,
    }

    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code != 200:
        return []

    data = resp.json()
    articles = []

    for a in data.get("articles", []):
        articles.append({
            "title": a.get("title"),
            "description": a.get("description"),
            "content": a.get("content"),
            "source": a.get("source", {}).get("name"),
            "url": a.get("url"),
            "published_at": _to_utc(a.get("publishedAt")),
            "provider": "newsapi",
        })

    return articles


# -------------------------------------------------
# GNews Collector
# -------------------------------------------------
def _fetch_gnews(company_name: str, days: int, limit: int) -> List[Dict]:
    api_key = os.getenv("GNEWS_API_KEY")
    if not api_key:
        return []

    url = "https://gnews.io/api/v4/search"
    from_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

    params = {
        "q": company_name,
        "from": from_date,
        "lang": "en",
        "max": limit,
        "token": api_key,
    }

    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code != 200:
        return []

    data = resp.json()
    articles = []

    for a in data.get("articles", []):
        articles.append({
            "title": a.get("title"),
            "description": a.get("description"),
            "content": a.get("content"),
            "source": a.get("source", {}).get("name"),
            "url": a.get("url"),
            "published_at": _to_utc(a.get("publishedAt")),
            "provider": "gnews",
        })

    return articles

# -------------------------------------------------
# Public Entry Point
# -------------------------------------------------
def collect_news_sentiment(
    company_name: str,
    days: int = 30,
    per_provider_limit: int = 20
) -> Dict:
    """
    Collects recent news articles for a company from NewsAPI and GNews.
    Data collection only. No sentiment, no LLM, no analysis.
    """

    newsapi_articles = _fetch_newsapi(company_name, days, per_provider_limit)
    gnews_articles = _fetch_gnews(company_name, days, per_provider_limit)

    all_articles = _dedupe_articles(newsapi_articles + gnews_articles)

    return {
        "company_name": company_name,
        "source": "news",
        "time_window_days": days,
        "article_count": len(all_articles),
        "articles": all_articles,
    }

# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    data = collect_news_sentiment("Microsoft", days=14)
    print("Articles:", data["article_count"])
    print(data)