"use client";

interface LogEntryProps {
  log: {
    id: number;
    level: string;
    message: string;
    component: string;
    created_at: string;
  };
}

const levelColors: Record<string, string> = {
  INFO: "#38bdf8",
  WARNING: "#fbbf24",
  ERROR: "#fb7185",
  SUCCESS: "#34d399",
};

const levelBg: Record<string, string> = {
  INFO: "rgba(56,189,248,0.08)",
  WARNING: "rgba(251,191,36,0.08)",
  ERROR: "rgba(251,113,133,0.08)",
  SUCCESS: "rgba(52,211,153,0.08)",
};

export default function LogEntry({ log }: LogEntryProps) {
  const color = levelColors[log.level] || "#94a3b8";
  const bg = levelBg[log.level] || "transparent";

  return (
    <div className="flex items-start gap-3 px-4 py-2.5 rounded-lg transition-colors hover:bg-white/3 font-mono text-xs"
      style={{ borderLeft: `2px solid ${color}40` }}>

      {/* Level badge */}
      <span className="flex-shrink-0 px-1.5 py-0.5 rounded text-xs font-bold"
        style={{ color, background: bg, minWidth: "52px", textAlign: "center" }}>
        {log.level}
      </span>

      {/* Timestamp */}
      <span className="flex-shrink-0" style={{ color: "#475569" }}>
        {new Date(log.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
      </span>

      {/* Component */}
      <span className="flex-shrink-0 text-electric-purple">[{log.component}]</span>

      {/* Message */}
      <span className="text-slate-300 break-all">{log.message}</span>
    </div>
  );
}
