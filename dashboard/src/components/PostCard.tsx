"use client";
import { motion } from "framer-motion";

interface PostCardProps {
  post: {
    id: number;
    title: string;
    caption?: string;
    status: string;
    created_at: string;
    published_at?: string;
    ig_media_id?: string;
  };
  index: number;
}

const gradients = [
  "linear-gradient(135deg, #0a1628, #1a0a2e)",
  "linear-gradient(135deg, #0a1a20, #0a2015)",
  "linear-gradient(135deg, #1a0a10, #1a1a0a)",
  "linear-gradient(135deg, #0a0a1a, #1a0a20)",
  "linear-gradient(135deg, #0a1a0a, #0a0a1a)",
];

const statusStyles: Record<string, string> = {
  published: "badge-published",
  pending: "badge-pending",
  failed: "badge-failed",
  design_ready: "badge-dry-run",
  dry_run_complete: "badge-dry-run",
  content_ready: "badge-pending",
};

export default function PostCard({ post, index }: PostCardProps) {
  const gradient = gradients[index % gradients.length];
  const statusClass = statusStyles[post.status] || "badge-pending";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.08 }}
      whileHover={{ y: -4, scale: 1.01 }}
      className="glass-card overflow-hidden cursor-pointer"
    >
      {/* Carousel preview placeholder */}
      <div className="h-48 relative flex items-center justify-center" style={{ background: gradient }}>
        {/* Grid overlay */}
        <div className="absolute inset-0 opacity-20"
          style={{ backgroundImage: "linear-gradient(rgba(56,189,248,0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.1) 1px, transparent 1px)", backgroundSize: "24px 24px" }} />
        {/* Glow center */}
        <div className="absolute w-24 h-24 rounded-full" style={{ background: "radial-gradient(circle, rgba(56,189,248,0.15) 0%, transparent 70%)" }} />
        {/* Content preview */}
        <div className="relative z-10 text-center px-4">
          <div className="text-xs font-bold text-electric-blue mb-1 tracking-widest">AI UPDATE</div>
          <p className="text-xs text-white/80 line-clamp-2 leading-relaxed">{post.title}</p>
        </div>
        {/* Slide dots */}
        <div className="absolute bottom-3 flex gap-1 justify-center w-full">
          {[0,1,2,3,4].map(i => (
            <div key={i} className={`rounded-full transition-all ${i === 0 ? "w-4 h-1.5 bg-electric-blue" : "w-1.5 h-1.5 bg-white/20"}`} />
          ))}
        </div>
      </div>

      {/* Info */}
      <div className="p-4">
        <div className="flex items-start justify-between gap-2 mb-2">
          <h3 className="text-sm font-semibold text-white line-clamp-2 leading-snug">{post.title}</h3>
          <span className={statusClass} style={{ flexShrink: 0 }}>{post.status.replace(/_/g, " ")}</span>
        </div>
        {post.caption && (
          <p className="text-xs line-clamp-2 mb-3" style={{ color: "#64748b" }}>{post.caption}</p>
        )}
        <div className="flex items-center justify-between text-xs" style={{ color: "#475569" }}>
          <span>{post.published_at ? new Date(post.published_at).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"}) : new Date(post.created_at).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})}</span>
          {post.ig_media_id && (
            <span className="text-electric-blue font-mono text-xs">ID: {post.ig_media_id.slice(-8)}</span>
          )}
        </div>
      </div>
    </motion.div>
  );
}
