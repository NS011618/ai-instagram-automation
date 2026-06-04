import { NextResponse } from "next/server";
import { readFileSync, existsSync } from "fs";
import path from "path";
import {
  mockStats, mockNews, mockPosts, mockAnalytics, mockLogs, mockSchedule
} from "@/lib/mock-data";

const DATA_FILE = path.join(process.cwd(), "..", "output", "dashboard_data.json");

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    if (existsSync(DATA_FILE)) {
      const raw = readFileSync(DATA_FILE, "utf-8");
      const data = JSON.parse(raw);
      return NextResponse.json({ source: "live", ...data });
    }
  } catch {
    // Fall through to mock
  }

  return NextResponse.json({
    source: "mock",
    generated_at: new Date().toISOString(),
    today: new Date().toISOString().split("T")[0],
    stats: mockStats,
    today_news: mockNews,
    today_posts: mockPosts,
    recent_posts: mockPosts,
    analytics: mockAnalytics,
    logs: mockLogs,
    schedule: mockSchedule,
  });
}
