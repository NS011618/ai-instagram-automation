"""Multi-source AI news aggregator."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import quote

import feedparser
import requests
from rich.console import Console

console = Console()

AI_KEYWORDS = [
    "artificial intelligence", "AI", "ChatGPT", "GPT-4", "Gemini", "Claude",
    "LLM", "large language model", "machine learning", "deep learning",
    "OpenAI", "Anthropic", "DeepSeek", "Meta AI", "Midjourney", "Runway",
    "ElevenLabs", "Stability AI", "Perplexity", "AI agent", "generative AI",
]

AI_RSS_FEEDS = [
    ("OpenAI Blog", "https://openai.com/blog/rss.xml"),
    ("Anthropic News", "https://www.anthropic.com/news/rss"),
    ("Google AI Blog", "https://blog.google/technology/ai/rss/"),
    ("HuggingFace Blog", "https://huggingface.co/blog/feed.xml"),
    ("MIT Tech Review AI", "https://www.technologyreview.com/topic/artificial-intelligence/feed/"),
    ("VentureBeat AI", "https://feeds.feedburner.com/venturebeat/SMIFU"),
    ("The Verge AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
    ("Wired AI", "https://www.wired.com/feed/tag/ai/latest/rss"),
]

AI_SUBREDDITS = [
    "artificial", "MachineLearning", "singularity", "ChatGPT", "AIAssistants",
]


@dataclass
class NewsItem:
    """A single news item from any source."""
    title: str
    summary: str
    source: str
    url: str
    published_at: str = ""
    score: int = 0  # upvotes / HN points
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "summary": self.summary,
            "source": self.source,
            "url": self.url,
            "published_at": self.published_at,
            "score": self.score,
        }


class NewsAPIFetcher:
    """Fetch news from NewsAPI.org."""

    BASE = "https://newsapi.org/v2"

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def search(self, limit: int = 20) -> list[NewsItem]:
        if not self.api_key or self.api_key.startswith("your_"):
            console.print("[dim]ℹ  NewsAPI key not set — skipping.[/dim]")
            return []
        query = "artificial intelligence OR ChatGPT OR Gemini OR Claude OR AI model OR LLM"
        try:
            resp = requests.get(
                f"{self.BASE}/everything",
                params={
                    "q": query,
                    "language": "en",
                    "sortBy": "publishedAt",
                    "pageSize": limit,
                    "apiKey": self.api_key,
                },
                timeout=15,
            )
            resp.raise_for_status()
            articles = resp.json().get("articles", [])
            items = []
            for a in articles:
                items.append(NewsItem(
                    title=a.get("title") or "",
                    summary=a.get("description") or a.get("content") or "",
                    source=a.get("source", {}).get("name", "NewsAPI"),
                    url=a.get("url") or "",
                    published_at=a.get("publishedAt") or "",
                ))
            console.print(f"[green]✓  NewsAPI: fetched {len(items)} articles[/green]")
            return items
        except Exception as e:
            console.print(f"[yellow]⚠  NewsAPI error: {e}[/yellow]")
            return []


class RSSFetcher:
    """Fetch AI news from predefined RSS feeds."""

    def __init__(self) -> None:
        feedparser.USER_AGENT = "AINewsBot/1.0 (+https://github.com/ai-autopilot)"

    def fetch_all(self, limit_per_feed: int = 5) -> list[NewsItem]:
        items: list[NewsItem] = []
        for source_name, url in AI_RSS_FEEDS:
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:limit_per_feed]:
                    summary = (
                        entry.get("summary")
                        or entry.get("description")
                        or entry.get("content", [{}])[0].get("value", "")
                    )
                    # Strip HTML tags simply
                    import re
                    summary = re.sub(r"<[^>]+>", "", summary)[:500]
                    pub = ""
                    if hasattr(entry, "published_parsed") and entry.published_parsed:
                        pub = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc).isoformat()
                    items.append(NewsItem(
                        title=entry.get("title", ""),
                        summary=summary,
                        source=source_name,
                        url=entry.get("link", ""),
                        published_at=pub,
                    ))
            except Exception as e:
                console.print(f"[yellow]⚠  RSS {source_name}: {e}[/yellow]")
        console.print(f"[green]✓  RSS feeds: fetched {len(items)} articles[/green]")
        return items


class HackerNewsFetcher:
    """Fetch AI-related stories from Hacker News via Algolia API."""

    ALGOLIA = "https://hn.algolia.com/api/v1"

    def fetch_top(self, limit: int = 15) -> list[NewsItem]:
        items: list[NewsItem] = []
        for keyword in ["AI", "LLM", "ChatGPT", "machine learning", "OpenAI"]:
            try:
                resp = requests.get(
                    f"{self.ALGOLIA}/search",
                    params={
                        "query": keyword,
                        "tags": "story",
                        "numericFilters": "points>10",
                        "hitsPerPage": 5,
                    },
                    timeout=10,
                )
                resp.raise_for_status()
                hits = resp.json().get("hits", [])
                for h in hits:
                    if not h.get("title"):
                        continue
                    items.append(NewsItem(
                        title=h["title"],
                        summary=h.get("story_text") or "",
                        source="Hacker News",
                        url=h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
                        published_at=h.get("created_at", ""),
                        score=h.get("points", 0),
                    ))
                time.sleep(0.2)
            except Exception as e:
                console.print(f"[yellow]⚠  HN '{keyword}': {e}[/yellow]")

        # Deduplicate by URL
        seen: set[str] = set()
        unique = []
        for item in sorted(items, key=lambda x: x.score, reverse=True):
            if item.url not in seen:
                seen.add(item.url)
                unique.append(item)
        console.print(f"[green]✓  HackerNews: fetched {len(unique)} stories[/green]")
        return unique[:limit]


class RedditFetcher:
    """Fetch hot posts from AI subreddits via PRAW."""

    def __init__(self, client_id: str, client_secret: str, user_agent: str) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self._reddit = None

    def _get_reddit(self):
        if self._reddit is None:
            import praw
            self._reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent,
            )
        return self._reddit

    def fetch_hot(self, limit_per_sub: int = 8) -> list[NewsItem]:
        if not self.client_id or self.client_id.startswith("your_"):
            console.print("[dim]ℹ  Reddit credentials not set — skipping.[/dim]")
            return []
        items: list[NewsItem] = []
        try:
            reddit = self._get_reddit()
            for sub_name in AI_SUBREDDITS:
                try:
                    sub = reddit.subreddit(sub_name)
                    for post in sub.hot(limit=limit_per_sub):
                        if post.is_self and not post.selftext:
                            continue
                        items.append(NewsItem(
                            title=post.title,
                            summary=post.selftext[:400] if post.is_self else post.url,
                            source=f"r/{sub_name}",
                            url=f"https://reddit.com{post.permalink}",
                            score=post.score,
                        ))
                except Exception as e:
                    console.print(f"[yellow]⚠  Reddit r/{sub_name}: {e}[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠  Reddit init error: {e}[/yellow]")
        console.print(f"[green]✓  Reddit: fetched {len(items)} posts[/green]")
        return items


def _is_ai_related(item: NewsItem) -> bool:
    """Basic keyword filter to remove non-AI news."""
    text = f"{item.title} {item.summary}".lower()
    return any(kw.lower() in text for kw in AI_KEYWORDS)


def _deduplicate(items: list[NewsItem]) -> list[NewsItem]:
    """Remove near-duplicate titles."""
    seen_titles: set[str] = set()
    unique: list[NewsItem] = []
    for item in items:
        title_key = item.title.lower()[:60]
        if title_key not in seen_titles and item.title:
            seen_titles.add(title_key)
            unique.append(item)
    return unique


def aggregate_news(
    news_api_key: str = "",
    reddit_client_id: str = "",
    reddit_client_secret: str = "",
    reddit_user_agent: str = "AINewsBot/1.0",
) -> list[dict]:
    """Aggregate news from all sources and return unified list."""
    console.print("[bold cyan]📰  Aggregating AI news from all sources...[/bold cyan]")

    all_items: list[NewsItem] = []

    # NewsAPI
    all_items.extend(NewsAPIFetcher(news_api_key).search(limit=20))

    # RSS Feeds
    all_items.extend(RSSFetcher().fetch_all(limit_per_feed=5))

    # Hacker News
    all_items.extend(HackerNewsFetcher().fetch_top(limit=15))

    # Reddit
    all_items.extend(
        RedditFetcher(reddit_client_id, reddit_client_secret, reddit_user_agent).fetch_hot()
    )

    # Filter and deduplicate
    ai_items = [i for i in all_items if _is_ai_related(i)]
    unique = _deduplicate(ai_items)

    console.print(
        f"[bold green]✅  Aggregated {len(unique)} unique AI news items "
        f"(from {len(all_items)} raw)[/bold green]"
    )
    return [item.to_dict() for item in unique]
