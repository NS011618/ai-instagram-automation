"""Google Gemini API client helpers."""
from __future__ import annotations

import json
import re
from typing import Any, Optional

from google import genai
from rich.console import Console

console = Console()

_SCORE_PROMPT = """You are an AI social media strategist. Score each news item for Instagram viral potential.

For each item return a JSON array with this exact schema:
[
  {{
    "index": <original 0-based index>,
    "title": "<title>",
    "viral_potential": <1-10>,
    "usefulness": <1-10>,
    "innovation": <1-10>,
    "engagement_potential": <1-10>,
    "total_score": <sum of above scores>,
    "why": "<one sentence on why this is viral-worthy>"
  }}
]

Score criteria:
- viral_potential: Would this make someone stop scrolling?
- usefulness: Is this practically useful to AI creators/businesses?
- innovation: Is this genuinely novel or a game-changer?
- engagement_potential: Would people comment, save, share this?

News items to score:
{news_json}

Return ONLY valid JSON array, no markdown, no explanation."""

_CONTENT_PROMPT = """You are a world-class AI social media content creator. Create a premium Instagram carousel post about this AI news story.

Story: {title}
Summary: {summary}
Source: {source}

Create content in this EXACT JSON format:
{{
  "slides": [
    {{
      "slide_number": 1,
      "type": "hook",
      "headline": "<6-10 word punchy hook headline — make it viral>",
      "subheadline": "<supporting line, 8-12 words>",
      "badge": "<one of: BREAKING, NEW, MUST KNOW, HOT TAKE, GAME CHANGER>"
    }},
    {{
      "slide_number": 2,
      "type": "what",
      "headline": "What Just Happened? 🤯",
      "body_points": ["<point 1, max 12 words>", "<point 2, max 12 words>", "<point 3, max 12 words>"]
    }},
    {{
      "slide_number": 3,
      "type": "why",
      "headline": "Why This Changes Everything ⚡",
      "body_points": ["<impact 1, max 12 words>", "<impact 2, max 12 words>", "<impact 3, max 12 words>"]
    }},
    {{
      "slide_number": 4,
      "type": "how",
      "headline": "How You Can Use This 🚀",
      "body_points": ["<use case 1, max 12 words>", "<use case 2, max 12 words>", "<use case 3, max 12 words>"]
    }},
    {{
      "slide_number": 5,
      "type": "cta",
      "headline": "Stay Ahead of AI 🧠",
      "cta_primary": "<engagement CTA like 'Would you use this?' or 'Save this now'>",
      "cta_secondary": "Follow @aipulse for daily AI updates",
      "cta_comment": "Comment below 👇"
    }}
  ],
  "caption": "<Full Instagram caption: 150-200 words. Start with a HOOK emoji line. Include what happened, why it matters, 2 CTAs (save/comment). End with 'Follow for daily AI updates 🤖'. Writing style: viral, punchy, modern, short sentences.>",
  "hashtags": "#ArtificialIntelligence #AI #ChatGPT #MachineLearning #AITools #AINews #TechNews #FutureOfAI #AIAutomation #GenerativeAI #AIAgents #DeepLearning #OpenAI #GoogleAI #TechUpdate #Innovation #AIStartups #Productivity #AICreator #DigitalTransformation #TechTrends #AIRevolution #SmartAI #AIBusiness #FutureTech #AIContent #AIMarketing #AIUpdate #TechWorld #AILife"
}}

IMPORTANT:
- Headlines must be SHORT, PUNCHY, VIRAL
- Body points max 12 words each
- Caption must be engaging and scroll-stopping
- Return ONLY valid JSON, no markdown"""


class GeminiClient:
    """Wrapper around Google Gemini API for content generation."""

    MODEL = "gemini-2.0-flash"

    def __init__(self, api_key: str) -> None:
        self.client = genai.Client(api_key=api_key)

    def generate_text(
        self, prompt: str, temperature: float = 0.8, max_tokens: int = 8192
    ) -> str:
        """Generate text from a prompt."""
        response = self.client.models.generate_content(
            model=self.MODEL,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )
        return response.text or ""

    def generate_json(self, prompt: str) -> Any:
        """Generate JSON-structured response. Parses and returns Python object."""
        raw = self.generate_text(prompt, temperature=0.3)
        # Strip markdown code fences if present
        cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            # Try to extract JSON from within the text
            match = re.search(r"(\[.*\]|\{.*\})", cleaned, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            raise ValueError(f"Gemini returned non-JSON: {cleaned[:200]}") from e

    def score_news(self, news_items: list[dict]) -> list[dict]:
        """Score a list of news items for Instagram viral potential.

        Returns the same items with added score fields, sorted by total_score descending.
        """
        console.print(f"[cyan]🧠  Scoring {len(news_items)} news items with Gemini...[/cyan]")

        # Batch into chunks of 20 to stay within token limits
        chunk_size = 20
        all_scored: list[dict] = []

        for chunk_start in range(0, len(news_items), chunk_size):
            chunk = news_items[chunk_start : chunk_start + chunk_size]
            simplified = [
                {"index": i, "title": item.get("title", ""), "summary": item.get("summary", "")[:200]}
                for i, item in enumerate(chunk)
            ]
            prompt = _SCORE_PROMPT.format(news_json=json.dumps(simplified, indent=2))
            try:
                scored = self.generate_json(prompt)
                # Merge scores back into original items
                score_map = {s["index"]: s for s in scored}
                for i, item in enumerate(chunk):
                    merged = dict(item)
                    if i in score_map:
                        s = score_map[i]
                        merged.update({
                            "viral_score": s.get("viral_potential", 0),
                            "usefulness_score": s.get("usefulness", 0),
                            "innovation_score": s.get("innovation", 0),
                            "engagement_score": s.get("engagement_potential", 0),
                            "total_score": s.get("total_score", 0),
                            "score_reason": s.get("why", ""),
                        })
                    all_scored.append(merged)
            except Exception as e:
                console.print(f"[yellow]⚠  Scoring chunk failed: {e}. Using zero scores.[/yellow]")
                for item in chunk:
                    all_scored.append({**item, "total_score": 0})

        all_scored.sort(key=lambda x: x.get("total_score", 0), reverse=True)
        return all_scored

    def generate_carousel_content(self, news_item: dict) -> dict:
        """Generate full carousel script, caption, and hashtags for one story."""
        console.print(f"[cyan]✍  Generating content: {news_item.get('title', '')[:60]}...[/cyan]")
        prompt = _CONTENT_PROMPT.format(
            title=news_item.get("title", ""),
            summary=news_item.get("summary", "")[:500],
            source=news_item.get("source", ""),
        )
        try:
            return self.generate_json(prompt)
        except Exception as e:
            console.print(f"[red]✗  Content generation failed: {e}[/red]")
            # Return minimal fallback content
            return {
                "slides": [
                    {"slide_number": 1, "type": "hook", "headline": news_item.get("title", "AI Update")[:50], "subheadline": "Stay ahead of the curve", "badge": "NEW"},
                    {"slide_number": 2, "type": "what", "headline": "What Just Happened? 🤯", "body_points": ["Major AI development detected", "Industry impact confirmed", "Full details inside"]},
                    {"slide_number": 3, "type": "why", "headline": "Why This Changes Everything ⚡", "body_points": ["Changes how we work", "New possibilities unlocked", "Massive user impact"]},
                    {"slide_number": 4, "type": "how", "headline": "How You Can Use This 🚀", "body_points": ["Boost your productivity today", "Automate repetitive tasks", "Stay competitive in AI age"]},
                    {"slide_number": 5, "type": "cta", "headline": "Stay Ahead of AI 🧠", "cta_primary": "Save this for later 🚀", "cta_secondary": "Follow @aipulse for daily AI updates", "cta_comment": "Comment below 👇"},
                ],
                "caption": f"🚨 {news_item.get('title', 'AI Update')}\n\nThis is one of the biggest AI updates you need to know about.\n\nSave this post for later 🔖\nFollow for daily AI updates 🤖",
                "hashtags": "#ArtificialIntelligence #AI #ChatGPT #MachineLearning #AITools #AINews #TechNews",
            }
