"""Publisher Agent — uploads carousel posts to Instagram via Graph API."""
from __future__ import annotations

import asyncio
from pathlib import Path

from rich.console import Console
from rich.table import Table

from core.config import Config
from core.database import Database
from core.image_server import ImageServer
from utils.instagram_api import InstagramPublisher

console = Console()


class PublisherAgent:
    """Orchestrates Instagram carousel publishing for all 5 posts."""

    def __init__(
        self,
        config: Config,
        db: Database,
        instagram: InstagramPublisher,
        image_server: ImageServer,
        dry_run: bool = False,
    ) -> None:
        self.config = config
        self.db = db
        self.instagram = instagram
        self.image_server = image_server
        self.dry_run = dry_run

    async def run(self, posts: list[dict]) -> list[dict]:
        """Publish all posts to Instagram. Returns results list."""
        console.rule("[bold cyan]📤  Publisher Agent Starting[/bold cyan]")
        mode = "[yellow]DRY RUN[/yellow]" if self.dry_run else "[bold green]LIVE[/bold green]"
        console.print(f"  Mode: {mode} | Posts to publish: {len(posts)}")
        self.db.save_log("INFO", f"Publisher agent started (dry_run={self.dry_run})", "publisher_agent")

        # Start image server
        public_base = await self.image_server.start()
        results: list[dict] = []

        try:
            for i, post in enumerate(posts, 1):
                console.print(f"\n[bold]📸  Post {i}/{len(posts)}:[/bold] {post.get('title', '')[:60]}")
                result = await self._publish_post(i, post, public_base)
                results.append(result)
                # Pause between posts to respect rate limits
                if i < len(posts):
                    await asyncio.sleep(3)

        finally:
            await self.image_server.stop()

        # Summary table
        self._print_results(results)
        self.db.save_log(
            "INFO",
            f"Publisher complete: {sum(1 for r in results if r.get('success'))} published",
            "publisher_agent",
        )
        return results

    async def _publish_post(self, index: int, post: dict, public_base: str) -> dict:
        """Publish a single carousel post."""
        post_id = post.get("post_id")
        slide_paths: list[str] = post.get("slide_paths", [])
        caption: str = post.get("caption", "")

        if not slide_paths:
            console.print(f"  [red]✗  Post {index}: No slide images found.[/red]")
            if post_id:
                self.db.update_post_status(post_id, "failed")
            return {"index": index, "success": False, "error": "No slide images"}

        # Build public URLs
        today = __import__("datetime").date.today().isoformat()
        public_urls: list[str] = []
        for path in slide_paths:
            # Convert absolute path to relative to carousels_dir
            try:
                rel = Path(path).relative_to(self.config.carousels_dir)
                url = self.image_server.get_public_url(str(rel).replace("\\", "/"))
            except ValueError:
                # Fallback: use filename
                url = f"{public_base}/carousels/{today}/post_{index}/{Path(path).name}"
            public_urls.append(url)

        console.print(f"  🌐 Image URLs ready ({len(public_urls)} slides)")
        for url in public_urls:
            console.print(f"     [dim]{url}[/dim]")

        if self.dry_run:
            console.print(f"  [yellow]  DRY RUN — skipping Instagram publish[/yellow]")
            if post_id:
                self.db.update_post_status(post_id, "dry_run_complete")
            return {"index": index, "success": True, "dry_run": True, "urls": public_urls}

        # Publish via Instagram API
        try:
            media_id = self.instagram.publish_carousel_post(public_urls, caption)
            if post_id:
                self.db.update_post_status(post_id, "published", ig_media_id=media_id)
                self.db.save_log(
                    "INFO",
                    f"Post {index} published. Media ID: {media_id}",
                    "publisher_agent",
                )
            console.print(f"  [bold green]✅  Post {index} published! IG ID: {media_id}[/bold green]")
            return {"index": index, "success": True, "media_id": media_id}

        except Exception as e:
            console.print(f"  [red]✗  Post {index} publish failed: {e}[/red]")
            if post_id:
                self.db.update_post_status(post_id, "failed")
            self.db.save_log("ERROR", f"Post {index} publish failed: {e}", "publisher_agent")
            return {"index": index, "success": False, "error": str(e)}

    def _print_results(self, results: list[dict]) -> None:
        table = Table(title="📊 Publish Results", show_header=True)
        table.add_column("Post", width=6)
        table.add_column("Status")
        table.add_column("Detail")
        for r in results:
            if r.get("dry_run"):
                table.add_row(f"#{r['index']}", "[yellow]DRY RUN[/yellow]", "Skipped (no actual upload)")
            elif r.get("success"):
                table.add_row(f"#{r['index']}", "[bold green]✅ Published[/bold green]", r.get("media_id", ""))
            else:
                table.add_row(f"#{r['index']}", "[red]✗ Failed[/red]", r.get("error", ""))
        console.print(table)
