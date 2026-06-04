"""Core configuration loader."""
from __future__ import annotations

import io
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

console = Console(force_terminal=True, highlight=False)

# Resolve project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
ENV_EXAMPLE = PROJECT_ROOT / ".env.example"


def _load_env() -> None:
    """Load .env file, falling back to .env.example for guidance."""
    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)
    elif ENV_EXAMPLE.exists():
        console.print(
            "[yellow]WARNING: No .env found. Copy .env.example to .env and fill in your keys.[/yellow]"
        )
        load_dotenv(ENV_EXAMPLE)
    else:
        console.print("[red]ERROR: Neither .env nor .env.example found.[/red]")


_load_env()


@dataclass
class Config:
    """All runtime configuration, loaded from environment variables."""

    # Instagram
    instagram_access_token: str = field(
        default_factory=lambda: os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
    )
    instagram_user_id: str = field(
        default_factory=lambda: os.getenv("INSTAGRAM_USER_ID", "")
    )
    instagram_username: str = field(
        default_factory=lambda: os.getenv("INSTAGRAM_USERNAME", "")
    )

    # Google Gemini
    gemini_api_key: str = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY", "")
    )

    # News API
    news_api_key: str = field(
        default_factory=lambda: os.getenv("NEWS_API_KEY", "")
    )

    # Reddit
    reddit_client_id: str = field(
        default_factory=lambda: os.getenv("REDDIT_CLIENT_ID", "")
    )
    reddit_client_secret: str = field(
        default_factory=lambda: os.getenv("REDDIT_CLIENT_SECRET", "")
    )
    reddit_user_agent: str = field(
        default_factory=lambda: os.getenv("REDDIT_USER_AGENT", "AINewsBot/1.0")
    )

    # ngrok
    ngrok_auth_token: str = field(
        default_factory=lambda: os.getenv("NGROK_AUTH_TOKEN", "")
    )
    public_url: str = field(
        default_factory=lambda: os.getenv("PUBLIC_URL", "")
    )

    # Image server
    image_server_port: int = field(
        default_factory=lambda: int(os.getenv("IMAGE_SERVER_PORT", "8765"))
    )
    image_server_host: str = field(
        default_factory=lambda: os.getenv("IMAGE_SERVER_HOST", "0.0.0.0")
    )

    # Schedule
    research_hour: int = field(
        default_factory=lambda: int(os.getenv("RESEARCH_HOUR", "8"))
    )
    research_minute: int = field(
        default_factory=lambda: int(os.getenv("RESEARCH_MINUTE", "0"))
    )
    content_hour: int = field(
        default_factory=lambda: int(os.getenv("CONTENT_HOUR", "8"))
    )
    content_minute: int = field(
        default_factory=lambda: int(os.getenv("CONTENT_MINUTE", "15"))
    )
    publish_hour: int = field(
        default_factory=lambda: int(os.getenv("PUBLISH_HOUR", "9"))
    )
    publish_minute: int = field(
        default_factory=lambda: int(os.getenv("PUBLISH_MINUTE", "0"))
    )
    timezone: str = field(
        default_factory=lambda: os.getenv("TIMEZONE", "Asia/Kolkata")
    )

    # Branding
    brand_name: str = field(
        default_factory=lambda: os.getenv("BRAND_NAME", "AI Pulse")
    )
    brand_handle: str = field(
        default_factory=lambda: os.getenv("BRAND_HANDLE", "@aipulse")
    )
    brand_watermark: bool = field(
        default_factory=lambda: os.getenv("BRAND_WATERMARK", "true").lower() == "true"
    )

    # Paths
    project_root: Path = field(default_factory=lambda: PROJECT_ROOT)
    output_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "output")
    carousels_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "output" / "carousels")
    captions_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "output" / "captions")
    db_path: Path = field(default_factory=lambda: PROJECT_ROOT / "output" / "automation.db")
    dashboard_data_path: Path = field(
        default_factory=lambda: PROJECT_ROOT / "output" / "dashboard_data.json"
    )

    def __post_init__(self) -> None:
        """Create required directories."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.carousels_dir.mkdir(parents=True, exist_ok=True)
        self.captions_dir.mkdir(parents=True, exist_ok=True)

    @property
    def required_keys(self) -> dict[str, str]:
        """Keys required for publishing (not just dry-run)."""
        return {
            "INSTAGRAM_ACCESS_TOKEN": self.instagram_access_token,
            "INSTAGRAM_USER_ID": self.instagram_user_id,
            "GEMINI_API_KEY": self.gemini_api_key,
        }

    @property
    def optional_keys(self) -> dict[str, str]:
        """Optional but recommended keys."""
        return {
            "NEWS_API_KEY": self.news_api_key,
            "REDDIT_CLIENT_ID": self.reddit_client_id,
            "REDDIT_CLIENT_SECRET": self.reddit_client_secret,
            "NGROK_AUTH_TOKEN": self.ngrok_auth_token,
        }

    def validate(self, require_instagram: bool = True) -> bool:
        """Validate configuration. Returns True if all required keys present."""
        missing: list[str] = []
        if require_instagram:
            for key, val in self.required_keys.items():
                if not val or val.startswith("your_"):
                    missing.append(key)
        else:
            if not self.gemini_api_key or self.gemini_api_key.startswith("your_"):
                missing.append("GEMINI_API_KEY")

        if missing:
            console.print(f"[red]✗  Missing required config keys: {', '.join(missing)}[/red]")
            console.print("[yellow]  → Edit your .env file and fill in the missing values.[/yellow]")
            return False
        return True

    def print_status(self) -> None:
        """Print a table showing which keys are configured."""
        table = Table(title="Configuration Status", show_header=True, header_style="bold cyan")
        table.add_column("Key", style="dim")
        table.add_column("Status")
        table.add_column("Value Preview")

        all_keys = {**self.required_keys, **self.optional_keys}
        for key, val in all_keys.items():
            if val and not val.startswith("your_"):
                preview = val[:6] + "..." + val[-4:] if len(val) > 12 else "***"
                table.add_row(key, "[green]✓ Set[/green]", preview)
            else:
                table.add_row(key, "[red]✗ Missing[/red]", "[dim]not set[/dim]")

        console.print(table)


# Singleton instance
_config: Config | None = None


def get_config() -> Config:
    """Return the singleton Config instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config
