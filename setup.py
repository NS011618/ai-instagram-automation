"""
One-time setup script for AI Instagram News Automation System.
Run this first: python setup.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()
ROOT = Path(__file__).resolve().parent


def check_python_version() -> bool:
    if sys.version_info < (3, 10):
        console.print(f"[red]✗  Python 3.10+ required. You have {sys.version}[/red]")
        return False
    console.print(f"[green]✓  Python {sys.version_info.major}.{sys.version_info.minor}[/green]")
    return True


def setup_env() -> bool:
    env_file = ROOT / ".env"
    env_example = ROOT / ".env.example"
    if env_file.exists():
        console.print("[green]✓  .env file exists[/green]")
        return True
    if env_example.exists():
        shutil.copy(env_example, env_file)
        console.print("[yellow]⚠  Created .env from .env.example — please fill in your API keys![/yellow]")
        return True
    console.print("[red]✗  Neither .env nor .env.example found[/red]")
    return False


def install_requirements() -> bool:
    req_file = ROOT / "requirements.txt"
    if not req_file.exists():
        console.print("[red]✗  requirements.txt not found[/red]")
        return False
    console.print("[cyan]📦  Installing Python dependencies...[/cyan]")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(req_file), "--quiet"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print(f"[red]✗  pip install failed:\n{result.stderr}[/red]")
        return False
    console.print("[green]✓  Dependencies installed[/green]")
    return True


def create_directories() -> bool:
    dirs = [
        ROOT / "output",
        ROOT / "output" / "carousels",
        ROOT / "output" / "captions",
        ROOT / "core",
        ROOT / "agents",
        ROOT / "utils",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
    console.print("[green]✓  Directories created[/green]")
    return True


def init_database() -> bool:
    try:
        from core.config import get_config
        from core.database import Database
        config = get_config()
        db = Database(config.db_path)
        console.print(f"[green]✓  Database initialized: {config.db_path}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗  Database init failed: {e}[/red]")
        return False


def verify_api_keys() -> dict[str, bool]:
    results: dict[str, bool] = {}
    try:
        from core.config import get_config
        config = get_config()

        # Gemini
        if config.gemini_api_key and not config.gemini_api_key.startswith("your_"):
            try:
                from google import genai
                client = genai.Client(api_key=config.gemini_api_key)
                resp = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents="Reply with exactly: OK"
                )
                results["Gemini API"] = "OK" in (resp.text or "")
            except Exception as e:
                console.print(f"[yellow]  Gemini: {e}[/yellow]")
                results["Gemini API"] = False
        else:
            results["Gemini API"] = False

        # NewsAPI
        if config.news_api_key and not config.news_api_key.startswith("your_"):
            try:
                import requests
                r = requests.get(
                    "https://newsapi.org/v2/top-headlines",
                    params={"apiKey": config.news_api_key, "country": "us", "pageSize": 1},
                    timeout=10,
                )
                results["NewsAPI"] = r.status_code == 200
            except Exception:
                results["NewsAPI"] = False
        else:
            results["NewsAPI"] = False

        # Instagram
        if config.instagram_access_token and not config.instagram_access_token.startswith("your_"):
            try:
                import requests
                r = requests.get(
                    f"https://graph.facebook.com/v21.0/me",
                    params={"access_token": config.instagram_access_token, "fields": "id"},
                    timeout=10,
                )
                results["Instagram API"] = r.status_code == 200
            except Exception:
                results["Instagram API"] = False
        else:
            results["Instagram API"] = False

        # Reddit
        results["Reddit API"] = bool(
            config.reddit_client_id and not config.reddit_client_id.startswith("your_")
        )

    except Exception as e:
        console.print(f"[red]✗  API verification error: {e}[/red]")

    return results


def print_next_steps() -> None:
    console.print(Panel(
        "\n".join([
            "[bold]Next Steps:[/bold]",
            "",
            "1. Fill in [cyan].env[/cyan] with your API keys:",
            "   • GEMINI_API_KEY (from aistudio.google.com)",
            "   • INSTAGRAM_ACCESS_TOKEN (from developers.facebook.com)",
            "   • INSTAGRAM_USER_ID (your IG Business account ID)",
            "   • NEWS_API_KEY (from newsapi.org)",
            "   • REDDIT_CLIENT_ID & SECRET (from reddit.com/prefs/apps)",
            "   • NGROK_AUTH_TOKEN (from ngrok.com, optional)",
            "",
            "2. Test the pipeline without posting:",
            "   [cyan]python main.py --dry-run[/cyan]",
            "",
            "3. Verify API connections:",
            "   [cyan]python main.py --verify[/cyan]",
            "",
            "4. Run live (publishes to Instagram):",
            "   [cyan]python main.py --publish-now[/cyan]",
            "",
            "5. Start the daily automation daemon:",
            "   [cyan]python main.py --daemon[/cyan]",
            "",
            "6. Launch the dashboard:",
            "   [cyan]cd dashboard && npm install && npm run dev[/cyan]",
            "   → Open http://localhost:3000",
        ]),
        title="✅ Setup Complete!",
        style="green",
    ))


def main() -> None:
    console.print(Panel("[bold cyan]AI Instagram Automation — Setup[/bold cyan]", style="cyan"))

    steps = [
        ("Python version", check_python_version),
        ("Environment file", setup_env),
        ("Directories", create_directories),
        ("Install dependencies", install_requirements),
        ("Initialize database", init_database),
    ]

    all_ok = True
    for name, fn in steps:
        try:
            ok = fn()
            if not ok:
                all_ok = False
        except Exception as e:
            console.print(f"[red]✗  {name} error: {e}[/red]")
            all_ok = False

    # API key verification
    console.print("\n[bold]🔑  Checking API keys...[/bold]")
    api_results = verify_api_keys()

    table = Table(title="API Key Status", show_header=True)
    table.add_column("Service")
    table.add_column("Status")
    for service, ok in api_results.items():
        status = "[bold green]✓ Connected[/bold green]" if ok else "[yellow]⚠ Not configured[/yellow]"
        table.add_row(service, status)
    console.print(table)

    print_next_steps()


if __name__ == "__main__":
    main()
