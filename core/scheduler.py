"""APScheduler-based cron scheduler for the automation pipeline."""
from __future__ import annotations

import signal
import sys
from typing import Callable

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from rich.console import Console

from core.config import Config
from core.database import Database

console = Console()


class AutomationScheduler:
    """Manages scheduled automation pipelines."""

    def __init__(
        self,
        config: Config,
        db: Database,
        research_fn: Callable,
        content_fn: Callable,
        publish_fn: Callable,
        blocking: bool = True,
    ) -> None:
        self.config = config
        self.db = db
        self.research_fn = research_fn
        self.content_fn = content_fn
        self.publish_fn = publish_fn

        SchedulerClass = BlockingScheduler if blocking else BackgroundScheduler
        self.scheduler = SchedulerClass(timezone=config.timezone)
        self._setup_jobs()
        self._setup_signal_handlers()

    def _setup_jobs(self) -> None:
        """Register all cron jobs."""
        cfg = self.config

        # 8:00 AM — Research + Filter
        self.scheduler.add_job(
            self._run_research,
            CronTrigger(
                hour=cfg.research_hour,
                minute=cfg.research_minute,
                timezone=cfg.timezone,
            ),
            id="research_job",
            name="AI News Research & Filter",
            replace_existing=True,
            misfire_grace_time=300,
        )

        # 8:15 AM — Content + Design
        self.scheduler.add_job(
            self._run_content,
            CronTrigger(
                hour=cfg.content_hour,
                minute=cfg.content_minute,
                timezone=cfg.timezone,
            ),
            id="content_job",
            name="Content & Carousel Design",
            replace_existing=True,
            misfire_grace_time=300,
        )

        # 9:00 AM — Publish
        self.scheduler.add_job(
            self._run_publish,
            CronTrigger(
                hour=cfg.publish_hour,
                minute=cfg.publish_minute,
                timezone=cfg.timezone,
            ),
            id="publish_job",
            name="Instagram Publishing",
            replace_existing=True,
            misfire_grace_time=300,
        )

        console.print(
            f"[cyan]📅  Scheduled:[/cyan] "
            f"Research @ {cfg.research_hour:02d}:{cfg.research_minute:02d}  |  "
            f"Content @ {cfg.content_hour:02d}:{cfg.content_minute:02d}  |  "
            f"Publish @ {cfg.publish_hour:02d}:{cfg.publish_minute:02d}  "
            f"({cfg.timezone})"
        )

    def _run_research(self) -> None:
        import asyncio
        self.db.save_log("INFO", "⏰ Scheduled research job started", "scheduler")
        console.print("[bold cyan]⏰  Running research pipeline...[/bold cyan]")
        try:
            asyncio.run(self.research_fn())
            self.db.save_log("INFO", "✅ Research pipeline completed", "scheduler")
        except Exception as e:
            console.print(f"[red]✗  Research job failed: {e}[/red]")
            self.db.save_log("ERROR", f"Research job failed: {e}", "scheduler")

    def _run_content(self) -> None:
        import asyncio
        self.db.save_log("INFO", "⏰ Scheduled content job started", "scheduler")
        console.print("[bold cyan]⏰  Running content pipeline...[/bold cyan]")
        try:
            asyncio.run(self.content_fn())
            self.db.save_log("INFO", "✅ Content pipeline completed", "scheduler")
        except Exception as e:
            console.print(f"[red]✗  Content job failed: {e}[/red]")
            self.db.save_log("ERROR", f"Content job failed: {e}", "scheduler")

    def _run_publish(self) -> None:
        import asyncio
        self.db.save_log("INFO", "⏰ Scheduled publish job started", "scheduler")
        console.print("[bold cyan]⏰  Running publish pipeline...[/bold cyan]")
        try:
            asyncio.run(self.publish_fn())
            self.db.save_log("INFO", "✅ Publish pipeline completed", "scheduler")
        except Exception as e:
            console.print(f"[red]✗  Publish job failed: {e}[/red]")
            self.db.save_log("ERROR", f"Publish job failed: {e}", "scheduler")

    def _setup_signal_handlers(self) -> None:
        """Graceful shutdown on SIGINT / SIGTERM."""
        def _shutdown(signum, frame):  # noqa: ANN001
            console.print("\n[yellow]⚡  Shutting down scheduler...[/yellow]")
            self.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, _shutdown)
        signal.signal(signal.SIGTERM, _shutdown)

    def start(self) -> None:
        """Start the scheduler (blocks if blocking=True)."""
        console.print("[bold green]🚀  Automation scheduler started. Press Ctrl+C to stop.[/bold green]")
        self.db.save_log("INFO", "Scheduler daemon started", "scheduler")
        self.scheduler.start()

    def stop(self) -> None:
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
        self.db.save_log("INFO", "Scheduler daemon stopped", "scheduler")

    def run_all_now(self) -> None:
        """Trigger all three jobs immediately (for manual full run)."""
        import asyncio
        console.print("[bold magenta]⚡  Running full pipeline immediately...[/bold magenta]")
        self._run_research()
        self._run_content()
        self._run_publish()
