"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { TrendingUp, Heart, Bookmark, Eye, MessageSquare } from "lucide-react";
import StatCard from "@/components/StatCard";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass-card p-3 text-xs">
      <p className="text-electric-blue font-semibold mb-1">{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color }}>{p.name}: {p.value.toLocaleString()}</p>
      ))}
    </div>
  );
};

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState<any[]>([]);
  const [stats, setStats] = useState<any>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/dashboard")
      .then(r => r.json())
      .then(d => {
        setAnalytics(d.analytics || []);
        setStats(d.stats || {});
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  // Group analytics by date
  const chartData = analytics.reduce((acc: any[], item: any) => {
    const date = item.date || item.checked_at?.split("T")[0] || "";
    const existing = acc.find(a => a.date === date);
    if (existing) {
      existing.reach = (existing.reach || 0) + (item.reach || 0);
      existing.likes = (existing.likes || 0) + (item.likes || 0);
      existing.saves = (existing.saves || 0) + (item.saves || 0);
    } else {
      acc.push({ date, reach: item.reach || 0, likes: item.likes || 0, saves: item.saves || 0 });
    }
    return acc;
  }, []).slice(-30).map(d => ({ ...d, date: d.date.slice(5) })); // MM-DD

  if (loading) {
    return <div className="flex justify-center py-20"><div className="w-8 h-8 rounded-full border-2 border-electric-blue border-t-transparent animate-spin" /></div>;
  }

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-2xl font-bold text-white">Analytics</h1>
        <p className="text-sm mt-0.5" style={{ color: "#64748b" }}>Performance metrics for all published posts</p>
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Reach" value={stats.total_reach || 0} icon={Eye} accentColor="#38bdf8" trend={8} delay={0} />
        <StatCard label="Total Likes" value={stats.total_likes || 0} icon={Heart} accentColor="#fb7185" trend={15} delay={0.1} />
        <StatCard label="Total Saves" value={stats.total_saves || 0} icon={Bookmark} accentColor="#34d399" trend={22} delay={0.2} />
        <StatCard label="Posts Published" value={stats.total_posts_all_time || 0} icon={TrendingUp} accentColor="#a78bfa" trend={5} delay={0.3} />
      </div>

      {/* Reach Chart */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="glass-card p-6">
        <h2 className="text-sm font-bold text-white mb-5">Reach & Likes (Last 30 Days)</h2>
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="reachGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#38bdf8" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="likesGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#fb7185" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#fb7185" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(56,189,248,0.06)" />
            <XAxis dataKey="date" tick={{ fill: "#475569", fontSize: 10 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: "#475569", fontSize: 10 }} axisLine={false} tickLine={false} />
            <Tooltip content={<CustomTooltip />} />
            <Legend wrapperStyle={{ fontSize: "12px", color: "#94a3b8" }} />
            <Area type="monotone" dataKey="reach" stroke="#38bdf8" fill="url(#reachGrad)" strokeWidth={2} dot={false} />
            <Area type="monotone" dataKey="likes" stroke="#fb7185" fill="url(#likesGrad)" strokeWidth={2} dot={false} />
          </AreaChart>
        </ResponsiveContainer>
      </motion.div>

      {/* Saves Chart */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="glass-card p-6">
        <h2 className="text-sm font-bold text-white mb-5">Saves Per Day</h2>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(56,189,248,0.06)" />
            <XAxis dataKey="date" tick={{ fill: "#475569", fontSize: 10 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: "#475569", fontSize: 10 }} axisLine={false} tickLine={false} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="saves" fill="#34d399" radius={[4, 4, 0, 0]} opacity={0.8} />
          </BarChart>
        </ResponsiveContainer>
      </motion.div>
    </div>
  );
}
