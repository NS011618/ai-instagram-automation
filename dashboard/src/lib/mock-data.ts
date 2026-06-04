// Mock data for dashboard — used when no backend data is available
export const mockStats = {
  today_posts: 5,
  published_today: 5,
  total_likes: 12480,
  total_saves: 3820,
  total_reach: 284500,
  total_posts_all_time: 87,
};

export const mockNews = [
  { id: 1, title: "OpenAI Releases GPT-5 with 10x Reasoning Capabilities", source: "OpenAI Blog", total_score: 38, selected: 1, batch_date: new Date().toISOString() },
  { id: 2, title: "Google Gemini Ultra 2.0 Surpasses Human Expert Benchmarks", source: "Google AI Blog", total_score: 36, selected: 1, batch_date: new Date().toISOString() },
  { id: 3, title: "Claude 3.7 Now Writes and Executes Code Autonomously", source: "Anthropic News", total_score: 35, selected: 1, batch_date: new Date().toISOString() },
  { id: 4, title: "Meta Releases Open-Source AI Agent Framework — Free for All", source: "r/artificial", total_score: 34, selected: 1, batch_date: new Date().toISOString() },
  { id: 5, title: "Runway Gen-3 Creates Photorealistic 4K Videos from Text", source: "Hacker News", total_score: 33, selected: 1, batch_date: new Date().toISOString() },
  { id: 6, title: "ElevenLabs Voice Cloning Now Works in Real-Time", source: "NewsAPI", total_score: 28, selected: 0, batch_date: new Date().toISOString() },
  { id: 7, title: "DeepSeek V3 Beats GPT-4 on Math at 10% of the Cost", source: "r/MachineLearning", total_score: 26, selected: 0, batch_date: new Date().toISOString() },
];

export const mockPosts = [
  { id: 1, title: "OpenAI Releases GPT-5", status: "published", ig_media_id: "17234567890", created_at: new Date(Date.now() - 7200000).toISOString(), published_at: new Date(Date.now() - 3600000).toISOString(), caption: "🚨 GPT-5 just dropped and it changes EVERYTHING...", batch_date: new Date().toISOString().split('T')[0] },
  { id: 2, title: "Gemini Ultra 2.0", status: "published", ig_media_id: "17234567891", created_at: new Date(Date.now() - 7000000).toISOString(), published_at: new Date(Date.now() - 3500000).toISOString(), caption: "🤯 Google just broke the AI leaderboard...", batch_date: new Date().toISOString().split('T')[0] },
  { id: 3, title: "Claude 3.7 Autonomous Coding", status: "published", ig_media_id: "17234567892", created_at: new Date(Date.now() - 6800000).toISOString(), published_at: new Date(Date.now() - 3400000).toISOString(), caption: "⚡ Claude can now write AND run your code...", batch_date: new Date().toISOString().split('T')[0] },
  { id: 4, title: "Meta Open-Source AI Agents", status: "published", ig_media_id: "17234567893", created_at: new Date(Date.now() - 6600000).toISOString(), published_at: new Date(Date.now() - 3300000).toISOString(), caption: "🚀 Meta just gave away $10M worth of AI tech for FREE...", batch_date: new Date().toISOString().split('T')[0] },
  { id: 5, title: "Runway Gen-3 4K Video", status: "published", ig_media_id: "17234567894", created_at: new Date(Date.now() - 6400000).toISOString(), published_at: new Date(Date.now() - 3200000).toISOString(), caption: "🎬 Text-to-4K video is here and it's insane...", batch_date: new Date().toISOString().split('T')[0] },
];

export const mockAnalytics = Array.from({ length: 30 }, (_, i) => ({
  date: new Date(Date.now() - (29 - i) * 86400000).toISOString().split('T')[0],
  reach: Math.floor(5000 + Math.random() * 15000 + i * 200),
  likes: Math.floor(200 + Math.random() * 800 + i * 8),
  saves: Math.floor(80 + Math.random() * 300 + i * 4),
  comments: Math.floor(20 + Math.random() * 100 + i * 2),
}));

export const mockLogs = [
  { id: 1, level: "INFO", message: "✅ All 5 posts published to Instagram successfully", component: "publisher_agent", created_at: new Date(Date.now() - 1800000).toISOString() },
  { id: 2, level: "INFO", message: "🎨 Carousel images generated for 5 posts", component: "design_agent", created_at: new Date(Date.now() - 2400000).toISOString() },
  { id: 3, level: "INFO", message: "✍ Content generated for 5 stories", component: "content_agent", created_at: new Date(Date.now() - 3000000).toISOString() },
  { id: 4, level: "INFO", message: "🏆 Top 5 stories selected from 47 candidates", component: "filter_agent", created_at: new Date(Date.now() - 3600000).toISOString() },
  { id: 5, level: "INFO", message: "📰 47 AI news items gathered from 4 sources", component: "research_agent", created_at: new Date(Date.now() - 4200000).toISOString() },
  { id: 6, level: "INFO", message: "⏰ Scheduled research job started", component: "scheduler", created_at: new Date(Date.now() - 4800000).toISOString() },
  { id: 7, level: "INFO", message: "🚀 Automation scheduler started", component: "scheduler", created_at: new Date(Date.now() - 86400000).toISOString() },
  { id: 8, level: "WARNING", message: "Reddit API rate limit reached — retrying in 60s", component: "news_sources", created_at: new Date(Date.now() - 86500000).toISOString() },
  { id: 9, level: "INFO", message: "✅ All 5 posts published to Instagram successfully", component: "publisher_agent", created_at: new Date(Date.now() - 90000000).toISOString() },
  { id: 10, level: "INFO", message: "ngrok tunnel established", component: "image_server", created_at: new Date(Date.now() - 90600000).toISOString() },
];

export const mockSchedule = {
  research: "08:00",
  content: "08:15",
  publish: "09:00",
  timezone: "Asia/Kolkata",
};
