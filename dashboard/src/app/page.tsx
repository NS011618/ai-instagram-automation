"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Activity, Eye, Heart, Bookmark, Newspaper, Play, TestTube2, TrendingUp } from "lucide-react";
import StatCard from "@/components/StatCard";
import PostCard from "@/components/PostCard";
import TimelineEvent from "@/components/TimelineEvent";

interface DashboardData {
  stats: { today_posts: number; published_today: number; total_reach: number; total_likes: number; total_saves: number };
  today_news: Array<{ id: number; title: string; source: string; total_score: number; selected: number }>;
  today_posts: Array<{ id: number; title: string; caption?: string; status: string; created_at: string; published_at?: string; ig_media_id?: string }>;
  logs: Array<{ id: number; level: string; message: string; component: string; created_at: string }>;
  schedule: { research: string; content: string; publish: string; timezone: string };
  source?: string;
}

export default function HomePage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/dashboard")
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 rounded-full border-2 border-electric-blue border-t-transparent animate-spin" />
      </div>
    );
  }

  if (!data) return <div className="text-slate-400 text-sm">Failed to load data.</div>;

  const { stats, today_news, today_posts, logs, schedule } = data;

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Mission Control</h1>
          <p className="text-sm mt-0.5" style={{ color: "#64748b" }}>
            {data.source === "mock" ? "⚠ Showing demo data — run the backend to see live data" : `Live data from backend · ${new Date().toLocaleDateString()}`}
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="btn-secondary text-sm"
            onClick={() => { if (confirm("Run dry-run pipeline?")) alert("Start it from terminal: python main.py --dry-run") }}
          >
            <TestTube2 size={14} className="inline mr-1" /> Dry Run
          </button>
          <button
            className="btn-primary text-sm"
            onClick={() => alert("Start from terminal: python main.py --publish-now")}
          >
            <Play size={14} className="inline mr-1" /> Run Now
          </button>
        </div>
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Posts Today" value={stats.today_posts} icon={Newspaper} accentColor="#38bdf8" trend={12} delay={0} />
        <StatCard label="Total Reach" value={stats.total_reach} icon={Eye} accentColor="#a78bfa" trend={8} delay={0.1} />
        <StatCard label="Total Likes" value={stats.total_likes} icon={Heart} accentColor="#fb7185" trend={15} delay={0.2} />
        <StatCard label="Total Saves" value={stats.total_saves} icon={Bookmark} accentColor="#34d399" trend={22} delay={0.3} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Today's Top 5 */}
        <div className="lg:col-span-2">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
            <div className="flex items-center gap-2 mb-4">
              <TrendingUp size={16} className="text-electric-blue" />
              <h2 className="text-base font-bold text-white">Today&#39;s Top 5 AI Stories</h2>
            </div>
            <div className="space-y-3">
              {today_news.filter(n => n.selected).slice(0, 5).map((item, i) => (
                <motion.div key={item.id} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.3 + i * 0.08 }}
                  className="glass-card p-4 flex items-center gap-4">
                  <span className="text-xs font-bold w-6 h-6 flex items-center justify-center rounded-full"
                    style={{ background: "rgba(56,189,248,0.15)", color: "#38bdf8" }}>
                    {i + 1}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-white truncate">{item.title}</p>
                    <p className="text-xs mt-0.5" style={{ color: "#64748b" }}>{item.source}</p>
                  </div>
                  {/* Score bar */}
                  <div className="flex-shrink-0 text-right">
                    <p className="text-xs font-bold text-electric-blue">{Math.round(item.total_score)}</p>
                    <div className="w-20 h-1 rounded-full mt-1" style={{ background: "rgba(56,189,248,0.1)" }}>
                      <div className="h-full rounded-full" style={{ width: `${Math.min(100, (item.total_score / 40) * 100)}%`, background: "linear-gradient(90deg, #38bdf8, #a78bfa)" }} />
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>

        {/* Schedule + Activity */}
        <div className="space-y-6">
          {/* Today's schedule */}
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="glass-card p-5">
            <div className="flex items-center gap-2 mb-4">
              <Activity size={15} className="text-electric-cyan" />
              <h2 className="text-sm font-bold text-white">Today&#39;s Schedule</h2>
            </div>
            <TimelineEvent time={schedule.research} title="Research & Filter" description="Aggregate AI news from 4 sources" status="done" delay={0} />
            <TimelineEvent time={schedule.content} title="Content & Design" description="Generate 5 carousel posts" status="done" delay={0.1} />
            <TimelineEvent time={schedule.publish} title="Publish to Instagram" description="Upload all 5 carousel posts" status={stats.published_today > 0 ? "done" : "pending"} delay={0.2} />
          </motion.div>

          {/* Recent logs */}
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }} className="glass-card p-5">
            <h2 className="text-sm font-bold text-white mb-3">Recent Logs</h2>
            <div className="space-y-2">
              {logs.slice(0, 5).map(log => (
                <div key={log.id} className="text-xs" style={{ fontFamily: "monospace" }}>
                  <span style={{ color: log.level === "ERROR" ? "#fb7185" : log.level === "WARNING" ? "#fbbf24" : "#38bdf8" }}>
                    [{log.level}]
                  </span>
                  <span className="ml-2 text-slate-300 line-clamp-1">{log.message}</span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>

      {/* Today's Posts */}
      {today_posts.length > 0 && (
        <div>
          <h2 className="text-base font-bold text-white mb-4">Today&#39;s Posts</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
            {today_posts.map((post, i) => (
              <PostCard key={post.id} post={post} index={i} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
