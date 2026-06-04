"""Content Agent — generates carousel scripts, captions, and hashtags."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from core.config import Config
from core.database import Database
from utils.gemini_client import GeminiClient

console = Console()


class ContentAgent:
    """Generates full content for each of the top 5 stories."""

    def __init__(self, config: Config, db: Database, gemini: GeminiClient) -> None:
        self.config = config
        self.db = db
        self.gemini = gemini

    async def run(self, top_stories: list[dict]) -> list[dict]:
        """Generate carousel scripts + captions for each story. Returns content list."""
        console.rule("[bold cyan]✍  Content Agent Starting[/bold cyan]")
        self.db.save_log("INFO", "Content agent started", "content_agent")

        content_list: list[dict] = []

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}")
        ) as progress:
            task = progress.add_task("Generating content...", total=len(top_stories))

            for i, story in enumerate(top_stories, 1):
                progress.update(task, description=f"Story {i}/{len(top_stories)}: {story.get('title', '')[:40]}...")
                try:
                    # Generate content via Gemini
                    content = self.gemini.generate_carousel_content(story)

                    # Build caption with hashtags
                    caption_text = content.get("caption", "")
                    hashtags = content.get("hashtags", "")
                    full_caption = f"{caption_text}\n\n{hashtags}"

                    # Save caption JSON
                    caption_file = self._save_caption(i, story, content, full_caption)

                    # Build post data
                    post_data = {
                        "title": story.get("title", ""),
                        "summary": story.get("summary", ""),
                        "source_url": story.get("url", ""),
                        "caption": full_caption,
                        "hashtags": hashtags,
                        "status": "content_ready",
                        "batch_date": date.today().isoformat(),
                        "slides": content.get("slides", []),
                        "carousel_dir": "",
                        "slide_paths": [],
                    }

                    # Save to DB
                    post_id = self.db.save_post(post_data)
                    post_data["post_id"] = post_id
                    post_data["caption_file"] = str(caption_file)
                    content_list.append(post_data)

                    console.print(f"  [green]✓[/green] Story {i} content generated (post_id={post_id})")

                except Exception as e:
                    console.print(f"  [red]✗ Story {i} content failed: {e}[/red]")
                    self.db.save_log("ERROR", f"Content gen failed for story {i}: {e}", "content_agent")

                progress.advance(task)

        self.db.save_log(
            "INFO",
            f"Content agent complete: {len(content_list)}/{len(top_stories)} stories",
            "content_agent",
        )
        console.print(f"[bold green]✅  Content generated for {len(content_list)} stories.[/bold green]")
        return content_list

    def _save_caption(
        self, index: int, story: dict, content: dict, full_caption: str
    ) -> Path:
        """Save caption and slide content to JSON file."""
        today = date.today().isoformat()
        caption_dir = self.config.captions_dir / today
        caption_dir.mkdir(parents=True, exist_ok=True)

        safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in story.get("title", "")[:30])
        caption_file = caption_dir / f"post_{index}_{safe_title}.json"

        data = {
            "post_number": index,
            "story": story,
            "slides": content.get("slides", []),
            "caption": content.get("caption", ""),
            "hashtags": content.get("hashtags", ""),
            "full_caption": full_caption,
        }
        with open(caption_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return caption_file
