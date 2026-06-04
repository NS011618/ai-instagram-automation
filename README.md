# 🤖 AI Instagram News Automation System

A fully autonomous AI-powered Instagram automation system that **researches, designs, writes, and publishes** 5 premium AI news carousel posts every day at 9:00 AM — with zero manual intervention.

Built with **Google Gemini AI**, **Python**, and a **Next.js dashboard**.

---

## 🗂 Project Structure

```
Agent/
├── main.py                  ← Main orchestrator (CLI entry point)
├── setup.py                 ← One-time setup script
├── requirements.txt
├── .env.example             ← Copy to .env and fill in your keys
│
├── agents/
│   ├── research_agent.py    ← Multi-source AI news crawler
│   ├── filter_agent.py      ← Gemini-powered story scorer/selector
│   ├── content_agent.py     ← Carousel script + caption generator
│   ├── design_agent.py      ← Premium carousel image renderer (Pillow)
│   └── publisher_agent.py   ← Instagram Graph API uploader
│
├── core/
│   ├── config.py            ← Environment config loader
│   ├── database.py          ← SQLite database layer
│   ├── scheduler.py         ← APScheduler cron jobs
│   └── image_server.py      ← Local HTTP + ngrok image hosting
│
├── utils/
│   ├── news_sources.py      ← NewsAPI + RSS + HackerNews + Reddit
│   ├── instagram_api.py     ← Instagram Graph API wrapper
│   └── gemini_client.py     ← Google Gemini API client
│
├── output/
│   ├── carousels/           ← Generated PNG carousel images
│   ├── captions/            ← Generated captions JSON
│   └── dashboard_data.json  ← Live data for dashboard
│
└── dashboard/               ← Next.js monitoring dashboard
    └── src/app/             ← Pages: /, /posts, /schedule, /analytics, /logs
```

---

## ⚡ Quick Start

### Step 1 — Run Setup

```bash
python setup.py
```

This installs dependencies, creates directories, initialises the database, and checks your API keys.

### Step 2 — Configure API Keys

Copy `.env.example` to `.env` and fill in your keys:

```bash
copy .env.example .env
```

| Key | Where to get it |
|-----|----------------|
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com) → API Keys |
| `INSTAGRAM_ACCESS_TOKEN` | [developers.facebook.com](https://developers.facebook.com) → Your App → Instagram |
| `INSTAGRAM_USER_ID` | Your Instagram Business Account numeric ID |
| `NEWS_API_KEY` | [newsapi.org](https://newsapi.org) → free tier |
| `REDDIT_CLIENT_ID` | [reddit.com/prefs/apps](https://reddit.com/prefs/apps) → Create App (script) |
| `REDDIT_CLIENT_SECRET` | Same Reddit App page |
| `NGROK_AUTH_TOKEN` | [ngrok.com](https://ngrok.com) → free account |

### Step 3 — Verify Everything Works

```bash
python main.py --verify
```

### Step 4 — Test Run (No Instagram Posting)

```bash
python main.py --dry-run
```

This runs the full pipeline (research → filter → content → design) but **skips** the actual Instagram upload. Check `output/carousels/` for generated images.

### Step 5 — Go Live

```bash
python main.py --publish-now
```

Runs the full pipeline AND publishes all 5 posts to Instagram immediately.

### Step 6 — Start Daily Automation

```bash
python main.py --daemon
```

Starts the scheduler daemon. Runs automatically every day:
- **8:00 AM** — Research + Filter
- **8:15 AM** — Content + Design
- **9:00 AM** — Publish to Instagram

---

## 📊 Dashboard

```bash
cd dashboard
npm run dev
```

Open **http://localhost:3000** to see:
- Live automation status
- Today's top 5 AI stories
- Carousel post previews
- Schedule timeline
- Analytics charts (reach, likes, saves)
- Real-time automation logs

---

## 🔧 CLI Reference

```bash
python main.py --daemon          # Start daily scheduler
python main.py --publish-now     # Run full pipeline now (live)
python main.py --dry-run         # Full pipeline, no Instagram posting
python main.py --research-only   # Only research + filter
python main.py --verify          # Check all API connections
python main.py --analytics       # Fetch analytics for recent posts
```

---

## 📸 Instagram Requirements

Your Instagram account must be:
1. A **Business or Creator account** (not personal)
2. Connected to a **Facebook Page**
3. Your Meta Developer App must have `instagram_business_content_publish` permission approved

---

## 🏗 How It Works

```
8:00 AM  ResearchAgent  → Fetches 30-50 AI news from NewsAPI + RSS + HackerNews + Reddit
         FilterAgent    → Gemini scores each story → selects top 5
8:15 AM  ContentAgent   → Gemini writes 5-slide carousel script + caption + hashtags
         DesignAgent    → Pillow renders 5 premium 1080×1080px PNG slides per post
9:00 AM  ImageServer    → Serves images via HTTP + ngrok public tunnel
         PublisherAgent → Instagram Graph API: create containers → publish carousel
```

---

## 🎨 Carousel Design

Each post = 5 slides rendered at **1080×1080px**:

| Slide | Content |
|-------|---------|
| 1 — Hook | Viral headline + badge (BREAKING/NEW/GAME CHANGER) + glow effects |
| 2 — What | What happened? — 3 key bullet points |
| 3 — Why | Why it matters — 3 impact points |
| 4 — How | How to use it — 3 creator/business use cases |
| 5 — CTA | Follow CTA + save prompt + engagement question |

Design: Deep space dark background, electric blue/purple/cyan accents, glassmorphism, glow effects, bold typography.

---

## 📦 Tech Stack

| Layer | Technology |
|-------|------------|
| AI | Google Gemini 2.0 Flash |
| News | NewsAPI + RSS (feedparser) + HackerNews + Reddit (PRAW) |
| Design | Pillow (PIL) |
| Scheduling | APScheduler |
| Image Hosting | aiohttp + pyngrok |
| Instagram | Meta Graph API v21 |
| Dashboard | Next.js 14 + Tailwind CSS + Framer Motion + Recharts |
| Database | SQLite |
