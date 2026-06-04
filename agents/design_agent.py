"""Design Agent — generates premium Instagram carousel images using Pillow."""
from __future__ import annotations

import math
import textwrap
from datetime import date
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from core.config import Config
from core.database import Database

console = Console()

# Carousel image dimensions (Instagram square)
W, H = 1080, 1080

# ── Color Palette ──────────────────────────────────────────────────────────────
BG_TOP = (4, 8, 16)          # #040810
BG_BOT = (10, 16, 35)        # #0A1023
ACCENT_BLUE = (56, 189, 248)  # #38BDF8
ACCENT_PURPLE = (167, 139, 250)  # #A78BFA
ACCENT_CYAN = (34, 211, 238)  # #22D3EE
ACCENT_GREEN = (52, 211, 153)  # #34D399
WHITE = (255, 255, 255)
OFF_WHITE = (226, 232, 240)   # #E2E8F0
MUTED = (100, 116, 139)       # #64748B
CARD_BG = (15, 23, 42, 200)   # rgba glassmorphism

BADGE_COLORS = {
    "BREAKING": ((239, 68, 68), (185, 28, 28)),    # red
    "NEW": ((56, 189, 248), (14, 116, 144)),         # blue
    "MUST KNOW": ((168, 85, 247), (109, 40, 217)),  # purple
    "HOT TAKE": ((251, 146, 60), (194, 65, 12)),    # orange
    "GAME CHANGER": ((52, 211, 153), (4, 120, 87)), # green
}


def _vertical_gradient(size: tuple[int, int], top: tuple, bot: tuple) -> Image.Image:
    """Create a vertical gradient image."""
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(size[1]):
        t = y / size[1]
        r = int(top[0] + (bot[0] - top[0]) * t)
        g = int(top[1] + (bot[1] - top[1]) * t)
        b = int(top[2] + (bot[2] - top[2]) * t)
        draw.line([(0, y), (size[0], y)], fill=(r, g, b))
    return img


def _add_grid_pattern(draw: ImageDraw.Draw, opacity: int = 18) -> None:
    """Subtle dot grid pattern."""
    for x in range(0, W, 54):
        for y in range(0, H, 54):
            r = int(opacity * 0.4)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, opacity))


def _add_glow(img: Image.Image, center: tuple[int, int], color: tuple, radius: int = 200) -> Image.Image:
    """Add a radial glow effect."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    steps = 8
    for i in range(steps):
        alpha = int(30 * (1 - i / steps))
        r_size = radius - i * (radius // steps)
        draw.ellipse(
            [center[0] - r_size, center[1] - r_size,
             center[0] + r_size, center[1] + r_size],
            fill=(*color[:3], alpha),
        )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=30))
    base = img.convert("RGBA")
    combined = Image.alpha_composite(base, glow)
    return combined.convert("RGB")


def _get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Try to load a font, fall back to default."""
    # Try common system font paths (Windows)
    font_paths = []
    if bold:
        font_paths = [
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
        ]
    else:
        font_paths = [
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
        ]
    for path in font_paths:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _draw_text_centered(
    draw: ImageDraw.Draw,
    text: str,
    y: int,
    font: ImageFont.ImageFont,
    color: tuple,
    max_width: int = 880,
    line_spacing: int = 12,
) -> int:
    """Draw centered, auto-wrapped text. Returns bottom Y position."""
    # Wrap text
    avg_char_w = font.getlength("A") if hasattr(font, "getlength") else 20
    max_chars = max(10, int(max_width / avg_char_w))
    lines = textwrap.wrap(text, width=max_chars)

    current_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        draw.text((x, current_y), line, font=font, fill=color)
        current_y += (bbox[3] - bbox[1]) + line_spacing

    return current_y


def _draw_slide_indicator(draw: ImageDraw.Draw, current: int, total: int = 5) -> None:
    """Draw slide progress dots at the bottom."""
    dot_r = 5
    spacing = 22
    total_w = (total - 1) * spacing
    start_x = (W - total_w) // 2
    y = H - 48
    for i in range(total):
        x = start_x + i * spacing
        if i == current - 1:
            draw.ellipse([x - dot_r, y - dot_r, x + dot_r, y + dot_r], fill=ACCENT_BLUE)
        else:
            draw.ellipse([x - dot_r, y - dot_r, x + dot_r, y + dot_r], fill=MUTED)


def _draw_brand(draw: ImageDraw.Draw, brand_handle: str) -> None:
    """Draw brand watermark at top."""
    font = _get_font(26)
    draw.text((48, 40), brand_handle, font=font, fill=(*ACCENT_BLUE, 200))


def _draw_accent_line(draw: ImageDraw.Draw, y: int, color: tuple = ACCENT_BLUE) -> None:
    """Draw a horizontal accent line."""
    draw.rectangle([80, y, W - 80, y + 2], fill=color)


def _rounded_rect(draw: ImageDraw.Draw, bbox: list, radius: int, fill: tuple) -> None:
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = bbox
    draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
    draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
    draw.ellipse([x1, y1, x1 + radius * 2, y1 + radius * 2], fill=fill)
    draw.ellipse([x2 - radius * 2, y1, x2, y1 + radius * 2], fill=fill)
    draw.ellipse([x1, y2 - radius * 2, x1 + radius * 2, y2], fill=fill)
    draw.ellipse([x2 - radius * 2, y2 - radius * 2, x2, y2], fill=fill)


# ── Slide Renderers ────────────────────────────────────────────────────────────

def _render_slide_1_hook(slide: dict, brand_handle: str) -> Image.Image:
    """Slide 1: Hook + headline + badge."""
    img = _vertical_gradient((W, H), BG_TOP, (8, 12, 30))
    img = _add_glow(img, (W // 2, 280), ACCENT_BLUE, 320)
    img = _add_glow(img, (80, H - 80), ACCENT_PURPLE, 180)

    img_rgba = img.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    _add_grid_pattern(draw, opacity=12)
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    img = img_rgba.convert("RGB")

    draw = ImageDraw.Draw(img)

    # Badge
    badge_text = slide.get("badge", "NEW")
    badge_colors = BADGE_COLORS.get(badge_text, BADGE_COLORS["NEW"])
    font_badge = _get_font(28, bold=True)
    badge_bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = badge_bbox[2] - badge_bbox[0] + 48
    bx = (W - bw) // 2
    by = 140
    _rounded_rect(draw, [bx, by, bx + bw, by + 44], 22, badge_colors[0])
    draw.text((bx + 24, by + 8), badge_text, font=font_badge, fill=WHITE)

    # Main headline
    font_h = _get_font(72, bold=True)
    _draw_text_centered(draw, slide.get("headline", ""), 220, font_h, WHITE, max_width=920, line_spacing=16)

    # Accent line
    _draw_accent_line(draw, 460, ACCENT_BLUE)

    # Subheadline
    font_sub = _get_font(38)
    _draw_text_centered(draw, slide.get("subheadline", ""), 490, font_sub, OFF_WHITE, max_width=840)

    # Decorative geometric element
    draw.rectangle([W // 2 - 1, 600, W // 2 + 1, 700], fill=(*ACCENT_CYAN, 80))
    for r in [20, 40, 60]:
        draw.ellipse([W//2 - r, 650 - r, W//2 + r, 650 + r], outline=(*ACCENT_BLUE, 40), width=1)

    _draw_slide_indicator(draw, 1)
    _draw_brand(draw, brand_handle)
    return img


def _render_slide_body(
    slide: dict,
    slide_num: int,
    accent: tuple,
    brand_handle: str,
) -> Image.Image:
    """Slides 2–4: Headline + bullet points."""
    glow_centers = [
        ((W // 3, 200), ACCENT_PURPLE),
        ((W * 2 // 3, 300), ACCENT_BLUE),
        ((W // 2, H - 200), ACCENT_CYAN),
    ]
    img = _vertical_gradient((W, H), BG_TOP, (6, 10, 24))
    for center, color in glow_centers[:1]:
        img = _add_glow(img, center, color, 250)

    draw = ImageDraw.Draw(img)
    _draw_brand(draw, brand_handle)

    # Slide headline
    font_h = _get_font(56, bold=True)
    bottom_y = _draw_text_centered(draw, slide.get("headline", ""), 130, font_h, WHITE, max_width=900)

    _draw_accent_line(draw, bottom_y + 20, accent)

    # Bullet points
    points = slide.get("body_points", [])
    font_pt = _get_font(40)
    y = bottom_y + 60
    for pt in points:
        # Bullet icon: colored dot
        dot_x, dot_y = 80, y + 18
        draw.ellipse([dot_x, dot_y, dot_x + 14, dot_y + 14], fill=accent)
        # Draw text
        draw.text((110, y), pt, font=font_pt, fill=OFF_WHITE)
        bbox = draw.textbbox((110, y), pt, font=font_pt)
        y += (bbox[3] - bbox[1]) + 32

    _draw_slide_indicator(draw, slide_num)
    return img


def _render_slide_5_cta(slide: dict, brand_handle: str) -> Image.Image:
    """Slide 5: CTA + follow prompt."""
    img = _vertical_gradient((W, H), (8, 4, 20), (4, 8, 24))
    img = _add_glow(img, (W // 2, H // 2), ACCENT_PURPLE, 380)
    img = _add_glow(img, (W // 2, 200), ACCENT_BLUE, 200)

    draw = ImageDraw.Draw(img)
    _draw_brand(draw, brand_handle)

    # Headline
    font_h = _get_font(64, bold=True)
    y = _draw_text_centered(draw, slide.get("headline", "Stay Ahead of AI 🧠"), 160, font_h, WHITE)

    _draw_accent_line(draw, y + 20, ACCENT_PURPLE)

    # Primary CTA box
    y += 60
    font_cta = _get_font(44, bold=True)
    cta_text = slide.get("cta_primary", "Save this post 🚀")
    bbox = draw.textbbox((0, 0), cta_text, font=font_cta)
    bw = min(bbox[2] - bbox[0] + 80, W - 120)
    bx = (W - bw) // 2
    _rounded_rect(draw, [bx, y, bx + bw, y + 72], 36, ACCENT_BLUE)
    x_text = bx + (bw - (bbox[2] - bbox[0])) // 2
    draw.text((x_text, y + 16), cta_text, font=font_cta, fill=(4, 8, 16))

    # Secondary CTA
    y += 100
    font_sec = _get_font(36)
    _draw_text_centered(draw, slide.get("cta_secondary", "Follow @aipulse"), y, font_sec, ACCENT_CYAN)

    # Comment CTA
    y += 60
    font_com = _get_font(34)
    _draw_text_centered(draw, slide.get("cta_comment", "Drop a comment 👇"), y, font_com, OFF_WHITE)

    # Decorative rings
    for r in [60, 100, 140]:
        draw.ellipse([W//2 - r, 820 - r, W//2 + r, 820 + r], outline=(*ACCENT_BLUE, 25), width=1)
    draw.ellipse([W//2 - 24, 796, W//2 + 24, 844], fill=ACCENT_BLUE)

    _draw_slide_indicator(draw, 5)
    return img


SLIDE_ACCENTS = [
    ACCENT_BLUE,
    ACCENT_PURPLE,
    ACCENT_CYAN,
    ACCENT_GREEN,
]


class DesignAgent:
    """Generates premium carousel images for each post using Pillow."""

    def __init__(self, config: Config, db: Database) -> None:
        self.config = config
        self.db = db

    async def run(self, content_list: list[dict]) -> list[dict]:
        """Generate carousel images for all posts. Returns updated content list."""
        console.rule("[bold cyan]🎨  Design Agent Starting[/bold cyan]")
        self.db.save_log("INFO", "Design agent started", "design_agent")

        today = date.today().isoformat()
        updated: list[dict] = []

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}")
        ) as progress:
            task = progress.add_task("Rendering slides...", total=len(content_list))

            for i, post in enumerate(content_list, 1):
                progress.update(task, description=f"Post {i}/{len(content_list)}: rendering 5 slides...")
                try:
                    slides_data = post.get("slides", [])
                    slide_paths = self._render_post(i, slides_data, today)

                    # Update post in DB
                    post_id = post.get("post_id")
                    carousel_dir = str(self.config.carousels_dir / today / f"post_{i}")
                    if post_id:
                        with self.db._conn() as conn:
                            import json
                            conn.execute(
                                "UPDATE posts SET carousel_dir=?, slide_paths=?, status=? WHERE id=?",
                                (carousel_dir, json.dumps(slide_paths), "design_ready", post_id),
                            )

                    post["carousel_dir"] = carousel_dir
                    post["slide_paths"] = slide_paths
                    updated.append(post)
                    console.print(f"  [green]✓[/green] Post {i}: {len(slide_paths)} slides rendered")

                except Exception as e:
                    console.print(f"  [red]✗ Post {i} design failed: {e}[/red]")
                    self.db.save_log("ERROR", f"Design failed for post {i}: {e}", "design_agent")
                    updated.append(post)

                progress.advance(task)

        self.db.save_log("INFO", f"Design agent complete: {len(updated)} posts", "design_agent")
        console.print(f"[bold green]✅  Carousel images generated for {len(updated)} posts.[/bold green]")
        return updated

    def _render_post(self, post_index: int, slides_data: list[dict], today: str) -> list[str]:
        """Render 5 slides for a post. Returns list of absolute file paths."""
        out_dir = self.config.carousels_dir / today / f"post_{post_index}"
        out_dir.mkdir(parents=True, exist_ok=True)
        brand = self.config.brand_handle
        paths: list[str] = []

        # Pad slides_data to 5 if necessary
        while len(slides_data) < 5:
            slides_data.append({})

        for slide_num in range(1, 6):
            slide = slides_data[slide_num - 1] if slide_num <= len(slides_data) else {}
            img = self._render_slide(slide_num, slide, brand)
            path = out_dir / f"slide_{slide_num}.png"
            img.save(str(path), "PNG", optimize=True)
            paths.append(str(path))

        return paths

    def _render_slide(self, slide_num: int, slide: dict, brand: str) -> Image.Image:
        """Dispatch to the correct renderer for each slide number."""
        if slide_num == 1:
            return _render_slide_1_hook(slide, brand)
        elif slide_num == 5:
            return _render_slide_5_cta(slide, brand)
        else:
            accent = SLIDE_ACCENTS[(slide_num - 1) % len(SLIDE_ACCENTS)]
            return _render_slide_body(slide, slide_num, accent, brand)
