"""SQLite database layer for the automation system."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Generator

from rich.console import Console

console = Console()


class Database:
    """SQLite ORM for posts, analytics, news items, and logs."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def _conn(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self) -> None:
        """Create all tables if they don't exist."""
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS news_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    summary TEXT,
                    source TEXT,
                    url TEXT,
                    published_at TEXT,
                    viral_score REAL DEFAULT 0,
                    usefulness_score REAL DEFAULT 0,
                    innovation_score REAL DEFAULT 0,
                    engagement_score REAL DEFAULT 0,
                    total_score REAL DEFAULT 0,
                    selected INTEGER DEFAULT 0,
                    batch_date TEXT NOT NULL,
                    created_at TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    news_item_id INTEGER REFERENCES news_items(id),
                    title TEXT NOT NULL,
                    summary TEXT,
                    source_url TEXT,
                    carousel_dir TEXT,
                    slide_paths TEXT,
                    caption TEXT,
                    hashtags TEXT,
                    ig_media_id TEXT,
                    status TEXT DEFAULT 'pending',
                    batch_date TEXT NOT NULL,
                    created_at TEXT DEFAULT (datetime('now')),
                    published_at TEXT
                );

                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    post_id INTEGER REFERENCES posts(id),
                    ig_media_id TEXT,
                    likes INTEGER DEFAULT 0,
                    comments INTEGER DEFAULT 0,
                    saves INTEGER DEFAULT 0,
                    shares INTEGER DEFAULT 0,
                    reach INTEGER DEFAULT 0,
                    impressions INTEGER DEFAULT 0,
                    checked_at TEXT DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    component TEXT DEFAULT 'system',
                    created_at TEXT DEFAULT (datetime('now'))
                );
            """)

    # ------------------------------------------------------------------ #
    # News Items                                                           #
    # ------------------------------------------------------------------ #

    def save_news_items(self, items: list[dict[str, Any]], batch_date: str | None = None) -> None:
        """Batch insert news items for today's batch."""
        if batch_date is None:
            batch_date = date.today().isoformat()
        with self._conn() as conn:
            conn.executemany(
                """INSERT INTO news_items
                   (title, summary, source, url, published_at, batch_date)
                   VALUES (:title, :summary, :source, :url, :published_at, :batch_date)""",
                [
                    {
                        "title": item.get("title", ""),
                        "summary": item.get("summary", ""),
                        "source": item.get("source", ""),
                        "url": item.get("url", ""),
                        "published_at": item.get("published_at", ""),
                        "batch_date": batch_date,
                    }
                    for item in items
                ],
            )

    def update_news_scores(
        self, item_id: int, scores: dict[str, float], selected: bool = False
    ) -> None:
        """Update scoring data for a news item."""
        with self._conn() as conn:
            conn.execute(
                """UPDATE news_items SET
                   viral_score=:viral, usefulness_score=:useful,
                   innovation_score=:innovation, engagement_score=:engagement,
                   total_score=:total, selected=:selected
                   WHERE id=:id""",
                {
                    "viral": scores.get("viral_potential", 0),
                    "useful": scores.get("usefulness", 0),
                    "innovation": scores.get("innovation", 0),
                    "engagement": scores.get("engagement_potential", 0),
                    "total": scores.get("total_score", 0),
                    "selected": 1 if selected else 0,
                    "id": item_id,
                },
            )

    def get_today_news(self) -> list[dict]:
        """Get all news items from today's batch."""
        today = date.today().isoformat()
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM news_items WHERE batch_date=? ORDER BY total_score DESC",
                (today,),
            ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------ #
    # Posts                                                                #
    # ------------------------------------------------------------------ #

    def save_post(self, post_data: dict[str, Any]) -> int:
        """Insert a new post and return its id."""
        batch_date = post_data.get("batch_date", date.today().isoformat())
        slide_paths = json.dumps(post_data.get("slide_paths", []))
        with self._conn() as conn:
            cur = conn.execute(
                """INSERT INTO posts
                   (news_item_id, title, summary, source_url, carousel_dir,
                    slide_paths, caption, hashtags, status, batch_date)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (
                    post_data.get("news_item_id"),
                    post_data.get("title", ""),
                    post_data.get("summary", ""),
                    post_data.get("source_url", ""),
                    post_data.get("carousel_dir", ""),
                    slide_paths,
                    post_data.get("caption", ""),
                    post_data.get("hashtags", ""),
                    post_data.get("status", "pending"),
                    batch_date,
                ),
            )
            return cur.lastrowid  # type: ignore[return-value]

    def update_post_status(
        self,
        post_id: int,
        status: str,
        ig_media_id: str | None = None,
    ) -> None:
        """Update post publish status."""
        published_at = datetime.utcnow().isoformat() if status == "published" else None
        with self._conn() as conn:
            conn.execute(
                """UPDATE posts SET status=?, ig_media_id=?, published_at=?
                   WHERE id=?""",
                (status, ig_media_id, published_at, post_id),
            )

    def get_today_posts(self) -> list[dict]:
        """Return posts for today."""
        today = date.today().isoformat()
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM posts WHERE batch_date=? ORDER BY id",
                (today,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_recent_posts(self, days: int = 7) -> list[dict]:
        """Return posts from the last N days."""
        since = (date.today() - timedelta(days=days)).isoformat()
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM posts WHERE batch_date>=? ORDER BY created_at DESC",
                (since,),
            ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------ #
    # Analytics                                                            #
    # ------------------------------------------------------------------ #

    def save_analytics(self, post_id: int, ig_media_id: str, data: dict[str, Any]) -> None:
        """Insert analytics snapshot for a post."""
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO analytics
                   (post_id, ig_media_id, likes, comments, saves, shares, reach, impressions)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (
                    post_id,
                    ig_media_id,
                    data.get("likes", 0),
                    data.get("comments", 0),
                    data.get("saves", 0),
                    data.get("shares", 0),
                    data.get("reach", 0),
                    data.get("impressions", 0),
                ),
            )

    def get_analytics(self, days: int = 30) -> list[dict]:
        """Return analytics for the last N days."""
        since = (datetime.utcnow() - timedelta(days=days)).isoformat()
        with self._conn() as conn:
            rows = conn.execute(
                """SELECT a.*, p.title FROM analytics a
                   LEFT JOIN posts p ON a.post_id=p.id
                   WHERE a.checked_at>=? ORDER BY a.checked_at DESC""",
                (since,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_total_stats(self) -> dict[str, int]:
        """Return aggregated totals across all analytics."""
        with self._conn() as conn:
            row = conn.execute(
                """SELECT COALESCE(SUM(likes),0) as total_likes,
                          COALESCE(SUM(comments),0) as total_comments,
                          COALESCE(SUM(saves),0) as total_saves,
                          COALESCE(SUM(reach),0) as total_reach,
                          COUNT(DISTINCT post_id) as total_posts
                   FROM analytics"""
            ).fetchone()
        return dict(row) if row else {}

    # ------------------------------------------------------------------ #
    # Logs                                                                 #
    # ------------------------------------------------------------------ #

    def save_log(self, level: str, message: str, component: str = "system") -> None:
        """Insert a log entry."""
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO logs (level, message, component) VALUES (?,?,?)",
                (level.upper(), message, component),
            )

    def get_logs(self, limit: int = 100, level: str | None = None) -> list[dict]:
        """Return recent log entries."""
        with self._conn() as conn:
            if level:
                rows = conn.execute(
                    "SELECT * FROM logs WHERE level=? ORDER BY created_at DESC LIMIT ?",
                    (level.upper(), limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM logs ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [dict(r) for r in rows]
