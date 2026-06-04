"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, Image, Calendar, BarChart3, ScrollText,
  Settings, Zap, Radio
} from "lucide-react";

const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/posts", label: "Posts", icon: Image },
  { href: "/schedule", label: "Schedule", icon: Calendar },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/logs", label: "Logs", icon: ScrollText },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 hidden lg:flex flex-col z-40"
        style={{ background: "rgba(4,8,16,0.95)", backdropFilter: "blur(20px)", borderRight: "1px solid rgba(56,189,248,0.08)" }}>

        {/* Logo */}
        <div className="flex items-center gap-3 px-6 py-5 border-b" style={{ borderColor: "rgba(56,189,248,0.08)" }}>
          <div className="w-9 h-9 rounded-xl flex items-center justify-center" style={{ background: "linear-gradient(135deg, #38bdf8, #a78bfa)" }}>
            <Zap size={18} className="text-white" />
          </div>
          <div>
            <p className="font-bold text-sm text-white">AI Autopilot</p>
            <p className="text-xs" style={{ color: "#64748b" }}>Instagram Automation</p>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 p-4 space-y-1">
          {navItems.map(({ href, label, icon: Icon }) => {
            const active = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={`sidebar-link ${active ? "active" : ""}`}
              >
                <Icon size={18} />
                <span>{label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Live Status */}
        <div className="p-4 border-t" style={{ borderColor: "rgba(56,189,248,0.08)" }}>
          <div className="glass-card p-3 flex items-center gap-3">
            <Radio size={14} className="text-electric-green animate-pulse" />
            <div>
              <p className="text-xs font-semibold text-electric-green">Automation Active</p>
              <p className="text-xs" style={{ color: "#64748b" }}>Next run: 08:00 AM</p>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
