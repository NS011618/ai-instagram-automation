"""Instagram Graph API wrapper for publishing carousel posts."""
from __future__ import annotations

import time
from typing import Optional

import requests
from rich.console import Console

console = Console()

GRAPH_BASE = "https://graph.facebook.com/v21.0"
CONTAINER_STATUS_POLL_INTERVAL = 4  # seconds
CONTAINER_STATUS_MAX_RETRIES = 15


class InstagramPublisher:
    """Wraps Instagram Graph API for carousel post publishing."""

    def __init__(self, access_token: str, user_id: str) -> None:
        self.access_token = access_token
        self.user_id = user_id
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "AINewsAutomation/1.0"})

    def _params(self, extra: dict | None = None) -> dict:
        p = {"access_token": self.access_token}
        if extra:
            p.update(extra)
        return p

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = f"{GRAPH_BASE}/{path}"
        resp = self.session.get(url, params=self._params(params), timeout=30)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, data: dict | None = None) -> dict:
        url = f"{GRAPH_BASE}/{path}"
        resp = self.session.post(url, data=self._params(data), timeout=30)
        if not resp.ok:
            console.print(f"[red]Instagram API error {resp.status_code}: {resp.text}[/red]")
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------ #
    # Token Management                                                     #
    # ------------------------------------------------------------------ #

    def verify_token(self) -> bool:
        """Check if the access token is valid."""
        try:
            result = self._get("me", {"fields": "id,name"})
            name = result.get("name", "unknown")
            console.print(f"[green]✓  Instagram token valid. Account: {name}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]✗  Instagram token invalid: {e}[/red]")
            return False

    def refresh_token(self) -> Optional[str]:
        """Exchange current short/long token for a new 60-day token."""
        try:
            result = self._get(
                "oauth/access_token",
                {
                    "grant_type": "fb_exchange_token",
                    "fb_exchange_token": self.access_token,
                },
            )
            new_token = result.get("access_token")
            if new_token:
                self.access_token = new_token
                console.print("[green]✓  Token refreshed successfully.[/green]")
            return new_token
        except Exception as e:
            console.print(f"[yellow]⚠  Token refresh failed: {e}[/yellow]")
            return None

    # ------------------------------------------------------------------ #
    # Container Creation                                                   #
    # ------------------------------------------------------------------ #

    def create_image_container(self, image_url: str, is_carousel_item: bool = True) -> str:
        """Create a single image media container. Returns creation_id."""
        data: dict = {
            "image_url": image_url,
            "media_type": "IMAGE",
        }
        if is_carousel_item:
            data["is_carousel_item"] = "true"

        result = self._post(f"{self.user_id}/media", data)
        container_id = result.get("id")
        if not container_id:
            raise ValueError(f"Failed to create image container for {image_url}: {result}")
        console.print(f"[dim]  Created container: {container_id}[/dim]")
        return container_id

    def _wait_for_container(self, container_id: str) -> bool:
        """Poll container status until FINISHED or ERROR."""
        for attempt in range(CONTAINER_STATUS_MAX_RETRIES):
            try:
                result = self._get(container_id, {"fields": "status_code"})
                status = result.get("status_code", "")
                if status == "FINISHED":
                    return True
                if status == "ERROR":
                    console.print(f"[red]✗  Container {container_id} errored.[/red]")
                    return False
                console.print(f"[dim]  Container {container_id} status: {status} (attempt {attempt+1})[/dim]")
                time.sleep(CONTAINER_STATUS_POLL_INTERVAL)
            except Exception as e:
                console.print(f"[yellow]⚠  Status poll error: {e}[/yellow]")
                time.sleep(CONTAINER_STATUS_POLL_INTERVAL)
        return False

    def create_carousel_container(
        self, children_ids: list[str], caption: str
    ) -> str:
        """Create a carousel container from child containers. Returns creation_id."""
        data = {
            "media_type": "CAROUSEL",
            "caption": caption,
            "children": ",".join(children_ids),
        }
        result = self._post(f"{self.user_id}/media", data)
        container_id = result.get("id")
        if not container_id:
            raise ValueError(f"Failed to create carousel container: {result}")
        console.print(f"[cyan]  Carousel container: {container_id}[/cyan]")
        return container_id

    # ------------------------------------------------------------------ #
    # Publishing                                                           #
    # ------------------------------------------------------------------ #

    def publish_container(self, container_id: str) -> str:
        """Publish a carousel container. Returns Instagram media ID."""
        result = self._post(
            f"{self.user_id}/media_publish",
            {"creation_id": container_id},
        )
        media_id = result.get("id")
        if not media_id:
            raise ValueError(f"Failed to publish container {container_id}: {result}")
        return media_id

    def publish_carousel_post(
        self, image_urls: list[str], caption: str
    ) -> str:
        """Full carousel publish flow: child containers → carousel → publish.

        Args:
            image_urls: List of 2–10 publicly accessible image URLs.
            caption: Post caption including hashtags.

        Returns:
            Instagram media ID of the published post.
        """
        if not 2 <= len(image_urls) <= 10:
            raise ValueError(f"Carousel requires 2–10 images, got {len(image_urls)}")

        console.print(f"[bold cyan]📤  Publishing carousel ({len(image_urls)} slides)...[/bold cyan]")

        # Step 1: Create child containers
        child_ids: list[str] = []
        for i, url in enumerate(image_urls, 1):
            console.print(f"  [{i}/{len(image_urls)}] Creating container for slide {i}...")
            cid = self.create_image_container(url, is_carousel_item=True)
            child_ids.append(cid)
            time.sleep(1)  # avoid rate limits

        # Step 2: Wait for all children to finish processing
        console.print("  ⏳ Waiting for containers to process...")
        for cid in child_ids:
            if not self._wait_for_container(cid):
                raise RuntimeError(f"Container {cid} failed to process")

        # Step 3: Create carousel container
        carousel_id = self.create_carousel_container(child_ids, caption)
        time.sleep(2)

        # Step 4: Wait for carousel container
        if not self._wait_for_container(carousel_id):
            raise RuntimeError(f"Carousel container {carousel_id} failed to process")

        # Step 5: Publish
        media_id = self.publish_container(carousel_id)
        console.print(f"[bold green]✅  Published! Instagram media ID: {media_id}[/bold green]")
        return media_id

    # ------------------------------------------------------------------ #
    # Analytics                                                            #
    # ------------------------------------------------------------------ #

    def get_media_insights(self, media_id: str) -> dict:
        """Fetch engagement metrics for a published post."""
        try:
            metrics = "impressions,reach,saved,likes,comments"
            result = self._get(
                f"{media_id}/insights",
                {"metric": metrics, "period": "lifetime"},
            )
            data_list = result.get("data", [])
            return {item["name"]: item.get("values", [{}])[0].get("value", 0) for item in data_list}
        except Exception as e:
            console.print(f"[yellow]⚠  Insights error for {media_id}: {e}[/yellow]")
            return {}

    def get_account_insights(self) -> dict:
        """Fetch account-level insights."""
        try:
            result = self._get(
                f"{self.user_id}/insights",
                {
                    "metric": "impressions,reach,profile_views,follower_count",
                    "period": "day",
                },
            )
            return {item["name"]: item.get("values", [{}])[0].get("value", 0)
                    for item in result.get("data", [])}
        except Exception as e:
            console.print(f"[yellow]⚠  Account insights error: {e}[/yellow]")
            return {}
