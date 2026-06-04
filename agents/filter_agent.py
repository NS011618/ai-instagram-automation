"""Filter Agent — scores and selects top 5 AI news stories."""
from __future__ import annotations

from rich.console import Console
from rich.table import Table

from core.config import Config
from core.database import Database
from utils.gemini_client import GeminiClient

console = Console()


class FilterAgent:
    """Uses Gemini to score news items and selects the top 5."""

    def __init__(self, config: Config, db: Database, gemini: GeminiClient) -> None:
        self.config = config
        self.db = db
        self.gemini = gemini

    async def run(self, news_items: list[dict]) -> list[dict]:
        """Score all items, select top 5. Returns top 5 stories with scores."""
        console.rule("[bold cyan]🎯  Filter Agent Starting[/bold cyan]")
        self.db.save_log("INFO", f"Filter agent started with {len(news_items)} items", "filter_agent")

        if not news_items:
            console.print("[yellow]⚠  No news items to filter.[/yellow]")
            return []

        try:
            # Score with Gemini
            scored = self.gemini.score_news(news_items)

            # Save scores to DB
            today_news = self.db.get_today_news()
            id_map = {item["title"]: item["id"] for item in today_news}

            top_5 = scored[:5]
            top_titles = {item.get("title", "") for item in top_5}

            for item in scored:
                item_id = id_map.get(item.get("title", ""))
                if item_id:
                    self.db.update_news_scores(
                        item_id,
                        {
                            "viral_potential": item.get("viral_score", 0),
                            "usefulness": item.get("usefulness_score", 0),
                            "innovation": item.get("innovation_score", 0),
                            "engagement_potential": item.get("engagement_score", 0),
                            "total_score": item.get("total_score", 0),
                        },
                        selected=item.get("title", "") in top_titles,
                    )

            self.db.save_log("INFO", f"Top 5 selected out of {len(scored)} scored items", "filter_agent")
            self._print_top5(top_5)
            return top_5

        except Exception as e:
            console.print(f"[red]✗  Filter agent failed: {e}[/red]")
            self.db.save_log("ERROR", f"Filter agent failed: {e}", "filter_agent")
            # Fallback: return first 5 without scoring
            return news_items[:5]

    def _print_top5(self, top_5: list[dict]) -> None:
        table = Table(title="🏆 Top 5 AI Stories Selected", show_header=True)
        table.add_column("Rank", width=5)
        table.add_column("Title", max_width=55)
        table.add_column("Score", width=7)
        table.add_column("Source", max_width=18)
        for i, item in enumerate(top_5, 1):
            score = item.get("total_score", 0)
            table.add_row(
                f"#{i}",
                item.get("title", "")[:55],
                f"[bold green]{score:.0f}[/bold green]",
                item.get("source", ""),
            )
        console.print(table)
