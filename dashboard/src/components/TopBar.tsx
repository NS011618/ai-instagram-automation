"use client";
import { useState, useEffect } from "react";
import { Bell, RefreshCw } from "lucide-react";

export default function TopBar() {
  const [time, setTime] = useState("");
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    const update = () => setTime(new Date().toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit" }));
    update();
    const t = setInterval(update, 1000);
    return () => clearInterval(t);
  }, []);

  const handleRefresh = () => {
    setRefreshing(true);
    setTimeout(() => { setRefreshing(false); window.location.reload(); }, 1000);
  };

  return (
    <header className="h-16 flex items-center justify-between px-6 border-b sticky top-0 z-30"
      style={{ background: "rgba(4,8,16,0.9)", backdropFilter: "blur(20px)", borderColor: "rgba(56,189,248,0.08)" }}>

      {/* Left: Title */}
      <div className="flex items-center gap-3">
        <span className="pulse-green" />
        <span className="text-sm font-semibold" style={{ color: "#94a3b8" }}>
          AI Autopilot <span style={{ color: "#38bdf8" }}>v1.0</span>
        </span>
      </div>

      {/* Right: Clock + actions */}
      <div className="flex items-center gap-4">
        <span className="text-sm font-mono" style={{ color: "#38bdf8" }}>{time}</span>
        <button onClick={handleRefresh}
          className="w-8 h-8 rounded-lg flex items-center justify-center transition-all hover:bg-white/5"
          style={{ border: "1px solid rgba(56,189,248,0.15)" }}>
          <RefreshCw size={14} style={{ color: "#94a3b8" }} className={refreshing ? "animate-spin" : ""} />
        </button>
        <button className="w-8 h-8 rounded-lg flex items-center justify-center transition-all hover:bg-white/5 relative"
          style={{ border: "1px solid rgba(56,189,248,0.15)" }}>
          <Bell size={14} style={{ color: "#94a3b8" }} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-electric-green rounded-full" />
        </button>
      </div>
    </header>
  );
}
