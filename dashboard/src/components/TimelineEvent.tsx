"use client";
import { motion } from "framer-motion";
import { CheckCircle2, Circle, Loader2, XCircle } from "lucide-react";

interface TimelineEventProps {
  time: string;
  title: string;
  description?: string;
  status: "done" | "running" | "pending" | "failed";
  color?: string;
  delay?: number;
}

const icons = {
  done: CheckCircle2,
  running: Loader2,
  pending: Circle,
  failed: XCircle,
};

const colors = {
  done: "#34d399",
  running: "#38bdf8",
  pending: "#64748b",
  failed: "#fb7185",
};

export default function TimelineEvent({ time, title, description, status, color, delay = 0 }: TimelineEventProps) {
  const Icon = icons[status];
  const c = color || colors[status];

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.4, delay }}
      className="flex gap-4"
    >
      {/* Timeline line + icon */}
      <div className="flex flex-col items-center">
        <div className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
          style={{ background: `${c}18`, border: `1px solid ${c}40` }}>
          <Icon size={15} style={{ color: c }} className={status === "running" ? "animate-spin" : ""} />
        </div>
        <div className="w-px flex-1 my-1" style={{ background: "rgba(56,189,248,0.1)" }} />
      </div>

      {/* Content */}
      <div className="pb-6 flex-1">
        <div className="flex items-baseline gap-2 mb-1">
          <span className="text-sm font-semibold text-white">{title}</span>
          <span className="text-xs font-mono" style={{ color: c }}>{time}</span>
        </div>
        {description && (
          <p className="text-xs leading-relaxed" style={{ color: "#64748b" }}>{description}</p>
        )}
      </div>
    </motion.div>
  );
}
