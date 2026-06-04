"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Calendar, Clock, CheckCircle2 } from "lucide-react";
import TimelineEvent from "@/components/TimelineEvent";

export default function SchedulePage() {
  const [schedule, setSchedule] = useState<any>(null);
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    fetch("/api/dashboard").then(r => r.json()).then(d => setSchedule(d.schedule));
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const getNextRun = () => {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    tomorrow.setHours(8, 0, 0, 0);
    const diff = Math.max(0, tomorrow.getTime() - now.getTime());
    const h = Math.floor(diff / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const s = Math.floor((diff % 60000) / 1000);
    return `${h}h ${m}m ${s}s`;
  };

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-2xl font-bold text-white">Schedule</h1>
        <p className="text-sm mt-0.5" style={{ color: "#64748b" }}>Daily automation timeline</p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Countdown */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="glass-card p-6 text-center">
          <Clock size={24} className="text-electric-blue mx-auto mb-3" />
          <p className="text-xs font-semibold uppercase tracking-widest mb-2" style={{ color: "#64748b" }}>Next Run In</p>
          <p className="text-3xl font-bold font-mono gradient-text">{getNextRun()}</p>
          <p className="text-xs mt-2" style={{ color: "#64748b" }}>Tomorrow at 08:00 AM</p>
        </motion.div>

        {/* Timezone */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6 text-center">
          <Calendar size={24} className="text-electric-purple mx-auto mb-3" />
          <p className="text-xs font-semibold uppercase tracking-widest mb-2" style={{ color: "#64748b" }}>Timezone</p>
          <p className="text-2xl font-bold text-white">{schedule?.timezone || "Asia/Kolkata"}</p>
          <p className="text-xs mt-2" style={{ color: "#64748b" }}>{now.toLocaleString()}</p>
        </motion.div>

        {/* Today Status */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="glass-card p-6 text-center">
          <CheckCircle2 size={24} className="text-electric-green mx-auto mb-3" />
          <p className="text-xs font-semibold uppercase tracking-widest mb-2" style={{ color: "#64748b" }}>Today&apos;s Status</p>
          <p className="text-2xl font-bold text-electric-green">Complete</p>
          <p className="text-xs mt-2" style={{ color: "#64748b" }}>All 5 posts published</p>
        </motion.div>
      </div>

      {/* Daily Timeline */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="glass-card p-6">
        <h2 className="text-base font-bold text-white mb-6">Today&apos;s Automation Timeline</h2>
        <div className="max-w-lg">
          <TimelineEvent time={schedule?.research || "08:00"} title="AI News Research" description="Aggregate news from NewsAPI, RSS feeds, HackerNews, and Reddit. Gather 30–50 stories." status="done" delay={0} />
          <TimelineEvent time="08:05" title="AI News Filtering" description="Gemini scores all stories on viral potential, usefulness, innovation. Selects top 5." status="done" delay={0.1} />
          <TimelineEvent time={schedule?.content || "08:15"} title="Content Generation" description="Generate 5-slide carousel script + Instagram caption + 30 hashtags per story." status="done" delay={0.2} />
          <TimelineEvent time="08:30" title="Carousel Design" description="Render 25 premium slide images (1080×1080px) with futuristic AI aesthetic." status="done" delay={0.3} />
          <TimelineEvent time="08:45" title="Image Server + ngrok" description="Start image server & open public URL tunnel for Instagram API access." status="done" delay={0.4} />
          <TimelineEvent time={schedule?.publish || "09:00"} title="Instagram Publishing" description="Upload all 5 carousel posts to Instagram via Graph API." status="done" delay={0.5} />
          <TimelineEvent time="09:15" title="Analytics Collection" description="Fetch engagement data for previously published posts." status="pending" delay={0.6} />
        </div>
      </motion.div>
    </div>
  );
}
