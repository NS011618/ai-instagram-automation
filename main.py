"""
AI Instagram News Automation — Main Orchestrator
=================================================
Usage:
  python main.py --daemon          # Start scheduler (runs daily at configured times)
  python main.py --publish-now     # Run full pipeline immediately (live publish)
  python main.py --dry-run         # Full pipeline without actual Instagram posting
  python main.py --research-only   # Only research + filter (no content/design/publish)
  python main.py --verify          # Verify all API connections
  python main.py --analytics       # Fetch analytics for recent posts
"""
from __future__ import annotations

import asyncio
import json
import sys
from datetime import date, datetime
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# ── Local imports ──────────────────────────────────────────────────────────────
from core.config import get_config
from core.database import Database
from core.image_server import ImageServer
from core.scheduler import AutomationScheduler
from agents.research_agent import ResearchAgent
from agents.filter_agent import FilterAgent
from agents.content_agent import ContentAgent
from agents.design_agent import DesignAgent
from agents.publisher_agent import PublisherAgent
from utils.gemini_client import GeminiClient
from utils.instagram_api import InstagramPublisher

console = Console()

BANNER = """
[bold cyan]
  ╔═══════════════════════════════════════════╗
  ║   AI Instagram News Automation System     ║
  ║   Powered by Google Gemini + Antigravity  ║
  ╚═══════════════════════════════════════════╝
[/bold cyan]"""


def build_components(config, require_instagram: bool = True):
    """Instantiate all core components."""
    db = Database(config.db_path)
    gemini = GeminiClient(config.gemini_api_key)
    instagram = InstagramPublisher(config.instagram_access_token, config.instagram_user_id)
    image_server = ImageServer(
        carousels_dir=config.carousels_dir,
        host=config.image_server_host,
        port=config.image_server_port,
        ngrok_auth_token=config.ngrok_auth_token,
        public_url_override=config.public_url,
    )
    return db, gemini, instagram, image_server


async def run_research_pipeline(config, db, gemini) -> list[dict]:
    """Phase 1: Research + Filter. Returns top 5 stories."""
    research = ResearchAgent(config, db)
    filter_ag = FilterAgent(config, db, gemini)

    news = await research.run()
    if not news:
        console.print("[red]No news gathered. Aborting pipeline.[/red]")
        return []

    top5 = await filter_ag.run(news)
    return top5


async def run_content_pipeline(config, db, gemini, top5: list[dict]) -> list[dict]:
    """Phase 2: Content generation + Carousel design."""
    content_ag = ContentAgent(config, db, gemini)
    design_ag = DesignAgent(config, db)

    content_list = await content_ag.run(top5)
    if not content_list:
        console.print("[red]No content generated. Aborting design.[/red]")
        return []

    designed = await design_ag.run(content_list)
    return designed


async def run_publish_pipeline(config, db, instagram, image_server, posts: list[dict], dry_run: bool = False) -> list[dict]:
    """Phase 3: Instagram publishing."""
    publisher = PublisherAgent(config, db, instagram, image_server, dry_run=dry_run)
    return await publisher.run(posts)


async def run_full_pipeline(config, db, gemini, instagram, image_server, dry_run: bool = False) -> None:
    """Full pipeline: research → filter → content → design → publish."""
    console.print(Panel("[bold]Running Full Automation Pipeline[/bold]", style="cyan"))

    # Phase 1
    top5 = await run_research_pipeline(config, db, gemini)
    if not top5:
        return

    # Phase 2
    designed = await run_content_pipeline(config, db, gemini, top5)
    if not designed:
        return

    # Phase 3
    results = await run_publish_pipeline(config, db, instagram, image_server, designed, dry_run=dry_run)

    # Export dashboard data
    export_dashboard_data(config, db)

    # Summary
    success = sum(1 for r in results if r.get("success"))
    console.print(Panel(
        f"[bold green]Pipeline complete![/bold green]\n"
        f"✅ Published: {success}/{len(results)}\n"
        f"📂 Carousels: {config.carousels_dir}\n"
        f"📊 Dashboard: {config.dashboard_data_path}",
        title="🎉 Done",
        style="green",
    ))


def export_dashboard_data(config, db) -> None:
    """Write dashboard_data.json for the Next.js dashboard."""
    try:
        today_posts = db.get_today_posts()
        recent_posts = db.get_recent_posts(days=7)
        analytics = db.get_analytics(days=30)
        logs = db.get_logs(limit=50)
        stats = db.get_total_stats()
        today_news = db.get_today_news()

        # Build published count
        published_today = sum(1 for p in today_posts if p.get("status") == "published")

        dashboard = {
            "generated_at": datetime.utcnow().isoformat(),
            "today": date.today().isoformat(),
            "stats": {
                "today_posts": len(today_posts),
                "published_today": published_today,
                "total_likes": stats.get("total_likes", 0),
                "total_saves": stats.get("total_saves", 0),
                "total_reach": stats.get("total_reach", 0),
                "total_posts_all_time": stats.get("total_posts", 0),
            },
            "today_news": today_news[:10],
            "today_posts": today_posts,
            "recent_posts": recent_posts,
            "analytics": analytics,
            "logs": logs,
            "schedule": {
                "research": f"{config.research_hour:02d}:{config.research_minute:02d}",
                "content": f"{config.content_hour:02d}:{config.content_minute:02d}",
                "publish": f"{config.publish_hour:02d}:{config.publish_minute:02d}",
                "timezone": config.timezone,
            },
        }

        config.dashboard_data_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config.dashboard_data_path, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, ensure_ascii=False, default=str)

        console.print(f"[dim]📊 Dashboard data exported → {config.dashboard_data_path}[/dim]")
    except Exception as e:
        console.print(f"[yellow]⚠  Dashboard export failed: {e}[/yellow]")


async def fetch_analytics(config, db, instagram) -> None:
    """Fetch and save analytics for recent published posts."""
    posts = db.get_recent_posts(days=7)
    console.print(f"[cyan]Fetching analytics for {len(posts)} recent posts...[/cyan]")
    for post in posts:
        media_id = post.get("ig_media_id")
        if not media_id:
            continue
        insights = instagram.get_media_insights(media_id)
        if insights:
            db.save_analytics(post["id"], media_id, insights)
            console.print(f"  ✓ {post['title'][:40]}: {insights}")
    console.print("[green]Analytics updated.[/green]")


# ── CLI ────────────────────────────────────────────────────────────────────────

@click.command()
@click.option("--daemon", is_flag=True, help="Start the scheduler daemon (runs daily)")
@click.option("--publish-now", "publish_now", is_flag=True, help="Run full pipeline immediately (live)")
@click.option("--dry-run", "dry_run", is_flag=True, help="Full pipeline without posting to Instagram")
@click.option("--research-only", "research_only", is_flag=True, help="Only run research + filter")
@click.option("--verify", is_flag=True, help="Verify all API connections")
@click.option("--analytics", is_flag=True, help="Fetch analytics for recent posts")
def cli(daemon, publish_now, dry_run, research_only, verify, analytics):
    """AI Instagram News Automation System."""
    console.print(BANNER)

    config = get_config()
    db = Database(config.db_path)

    if verify:
        console.print("[bold]🔍  Verifying API connections...[/bold]")
        config.print_status()
        if config.gemini_api_key and not config.gemini_api_key.startswith("your_"):
            try:
                gemini = GeminiClient(config.gemini_api_key)
                result = gemini.generate_text("Say 'Gemini OK' and nothing else.")
                console.print(f"[green]✓  Gemini: {result.strip()[:40]}[/green]")
            except Exception as e:
                console.print(f"[red]✗  Gemini: {e}[/red]")
        if config.instagram_access_token and not config.instagram_access_token.startswith("your_"):
            ig = InstagramPublisher(config.instagram_access_token, config.instagram_user_id)
            ig.verify_token()
        return

    if not config.validate(require_instagram=not dry_run and not research_only):
        sys.exit(1)

    gemini = GeminiClient(config.gemini_api_key)
    instagram = InstagramPublisher(config.instagram_access_token, config.instagram_user_id)
    image_server = ImageServer(
        carousels_dir=config.carousels_dir,
        host=config.image_server_host,
        port=config.image_server_port,
        ngrok_auth_token=config.ngrok_auth_token,
        public_url_override=config.public_url,
    )

    if analytics:
        asyncio.run(fetch_analytics(config, db, instagram))
        return

    if research_only:
        asyncio.run(run_research_pipeline(config, db, gemini))
        return

    if publish_now or dry_run:
        asyncio.run(run_full_pipeline(config, db, gemini, instagram, image_server, dry_run=dry_run))
        return

    if daemon:
        # Create scheduler pipeline wrappers
        async def research_pipeline():
            top5 = await run_research_pipeline(config, db, gemini)
            # Store for next stage
            db.save_log("INFO", f"Research pipeline stored {len(top5)} top stories", "main")

        async def content_pipeline():
            top5 = db.get_today_news()
            top5_selected = [n for n in top5 if n.get("selected")][:5]
            if not top5_selected:
                console.print("[yellow]No selected stories found. Running research first...[/yellow]")
                top5_selected = await run_research_pipeline(config, db, gemini)
            await run_content_pipeline(config, db, gemini, top5_selected)

        async def publish_pipeline():
            posts = db.get_today_posts()
            design_ready = [p for p in posts if p.get("status") == "design_ready"]
            if not design_ready:
                console.print("[yellow]No design-ready posts. Running full pipeline...[/yellow]")
                await run_full_pipeline(config, db, gemini, instagram, image_server, dry_run=False)
            else:
                import json as _json
                for post in design_ready:
                    if isinstance(post.get("slide_paths"), str):
                        post["slide_paths"] = _json.loads(post["slide_paths"])
                await run_publish_pipeline(config, db, instagram, image_server, design_ready)
                export_dashboard_data(config, db)

        scheduler = AutomationScheduler(
            config=config,
            db=db,
            research_fn=research_pipeline,
            content_fn=content_pipeline,
            publish_fn=publish_pipeline,
            blocking=True,
        )
        scheduler.start()
        return

    # Default: show help
    console.print("[yellow]No mode specified. Use --help to see available options.[/yellow]")
    console.print("Quick start:\n  [cyan]python main.py --dry-run[/cyan]   ← Full pipeline (no posting)\n  [cyan]python main.py --daemon[/cyan]     ← Start daily scheduler")


if __name__ == "__main__":
    cli()
