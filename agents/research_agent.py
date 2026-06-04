"""Research Agent — aggregates AI news from multiple sources."""
from __future__ import annotations

from rich.console import Console
from rich.table import Table

from core.config import Config
from core.database import Database
from utils.news_sources import aggregate_news

console = Console()


class ResearchAgent:
    """Fetches AI news from NewsAPI, RSS, HackerNews, and Reddit."""

    def __init__(self, config: Config, db: Database) -> None:
        self.config = config
        self.db = db

    async def run(self) -> list[dict]:
        """Run the research pipeline. Returns raw news items list."""
        console.rule("[bold cyan]🔍  Research Agent Starting[/bold cyan]")
        self.db.save_log("INFO", "Research agent started", "research_agent")

        try:
            items = aggregate_news(
                news_api_key=self.config.news_api_key,
                reddit_client_id=self.config.reddit_client_id,
                reddit_client_secret=self.config.reddit_client_secret,
                reddit_user_agent=self.config.reddit_user_agent,
            )

            if not items:
                console.print("[yellow]⚠  No news items found. Check API keys.[/yellow]")
                self.db.save_log("WARNING", "No news items found", "research_agent")
                return []

            # Save to database
            self.db.save_news_items(items)
            self.db.save_log(
                "INFO",
                f"Research complete: {len(items)} items gathered",
                "research_agent",
            )

            # Display summary table
            self._print_summary(items)
            return items

        except Exception as e:
            console.print(f"[red]✗  Research agent failed: {e}[/red]")
            self.db.save_log("ERROR", f"Research agent failed: {e}", "research_agent")
            raise

    def _print_summary(self, items: list[dict]) -> None:
        table = Table(title=f"📰 {len(items)} AI News Items Gathered", show_header=True)
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", max_width=60)
        table.add_column("Source", max_width=20)
        for i, item in enumerate(items[:10], 1):
            table.add_row(str(i), item.get("title", "")[:60], item.get("source", ""))
        if len(items) > 10:
            table.add_row("...", f"+ {len(items)-10} more", "")
        console.print(table)
