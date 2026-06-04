"""Async HTTP image server with optional ngrok tunnel."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

from aiohttp import web
from rich.console import Console

console = Console()


class ImageServer:
    """Serves carousel images over HTTP with optional ngrok public tunnel."""

    def __init__(
        self,
        carousels_dir: Path,
        host: str = "0.0.0.0",
        port: int = 8765,
        ngrok_auth_token: str = "",
        public_url_override: str = "",
    ) -> None:
        self.carousels_dir = carousels_dir
        self.host = host
        self.port = port
        self.ngrok_auth_token = ngrok_auth_token
        self.public_url_override = public_url_override
        self._runner: Optional[web.AppRunner] = None
        self._site: Optional[web.TCPSite] = None
        self._tunnel = None
        self.public_base_url: str = ""

    async def start(self) -> str:
        """Start HTTP server and optionally open ngrok tunnel. Returns public base URL."""
        app = web.Application()
        app.router.add_static("/carousels", self.carousels_dir, show_index=True)
        app.router.add_get("/health", self._health_handler)

        self._runner = web.AppRunner(app)
        await self._runner.setup()
        self._site = web.TCPSite(self._runner, self.host, self.port)
        await self._site.start()
        console.print(f"[green]🖼  Image server started on http://{self.host}:{self.port}[/green]")

        # Determine public URL
        if self.public_url_override:
            self.public_base_url = self.public_url_override.rstrip("/")
            console.print(f"[cyan]🌐  Using override public URL: {self.public_base_url}[/cyan]")
        elif self.ngrok_auth_token:
            self.public_base_url = await self._start_ngrok()
        else:
            self.public_base_url = f"http://localhost:{self.port}"
            console.print(
                "[yellow]⚠  No ngrok token. Images served locally "
                f"({self.public_base_url}) — Instagram API requires public URLs.[/yellow]"
            )

        return self.public_base_url

    async def _start_ngrok(self) -> str:
        """Start ngrok tunnel and return public URL."""
        try:
            from pyngrok import ngrok, conf

            conf.get_default().auth_token = self.ngrok_auth_token
            tunnel = ngrok.connect(self.port, "http")
            self._tunnel = tunnel
            public_url = tunnel.public_url.replace("http://", "https://")
            console.print(f"[bold green]🌐  ngrok tunnel: {public_url}[/bold green]")
            return public_url
        except Exception as e:
            console.print(f"[yellow]⚠  ngrok failed ({e}). Falling back to localhost.[/yellow]")
            return f"http://localhost:{self.port}"

    async def stop(self) -> None:
        """Stop HTTP server and close ngrok tunnel."""
        if self._tunnel:
            try:
                from pyngrok import ngrok
                ngrok.disconnect(self._tunnel.public_url)
                ngrok.kill()
            except Exception:
                pass
        if self._runner:
            await self._runner.cleanup()
        console.print("[dim]🖼  Image server stopped.[/dim]")

    def get_public_url(self, relative_path: str) -> str:
        """Convert a local carousel image path to a public URL.

        Args:
            relative_path: Path relative to carousels_dir, e.g. '2024-01-01/post_1/slide_1.png'

        Returns:
            Full public URL string.
        """
        clean = relative_path.replace("\\", "/").lstrip("/")
        return f"{self.public_base_url}/carousels/{clean}"

    @staticmethod
    async def _health_handler(request: web.Request) -> web.Response:
        return web.json_response({"status": "ok"})
