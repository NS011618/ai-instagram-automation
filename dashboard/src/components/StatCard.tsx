"use client";
import { motion } from "framer-motion";
import { LucideIcon, TrendingUp, TrendingDown } from "lucide-react";

interface StatCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  trend?: number;
  accentColor?: string;
  delay?: number;
}

export default function StatCard({ label, value, icon: Icon, trend, accentColor = "#38bdf8", delay = 0 }: StatCardProps) {
  const trendPos = trend !== undefined && trend > 0;
  const trendNeg = trend !== undefined && trend < 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.4, delay, ease: "easeOut" }}
      whileHover={{ y: -3, scale: 1.02 }}
      className="glass-card p-5 cursor-default"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center"
          style={{ background: `${accentColor}18`, border: `1px solid ${accentColor}30` }}>
          <Icon size={18} style={{ color: accentColor }} />
        </div>
        {trend !== undefined && (
          <div className={`flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded-full ${trendPos ? "bg-green-500/10 text-green-400" : trendNeg ? "bg-red-500/10 text-red-400" : "bg-slate-500/10 text-slate-400"}`}>
            {trendPos ? <TrendingUp size={11} /> : <TrendingDown size={11} />}
            {Math.abs(trend)}%
          </div>
        )}
      </div>
      <p className="text-2xl font-bold text-white mb-1">{typeof value === "number" ? value.toLocaleString() : value}</p>
      <p className="text-xs font-medium" style={{ color: "#64748b" }}>{label}</p>
    </motion.div>
  );
}
