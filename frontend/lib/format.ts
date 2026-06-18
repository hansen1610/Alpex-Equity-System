import type { Direction, Grade, TrendDir } from "./api";

export const fmt = (n: number | null | undefined, d = 2): string =>
  n == null || Number.isNaN(n) ? "—" : Number(n).toFixed(d);

export const fmtPct = (n: number | null | undefined, d = 1): string =>
  n == null || Number.isNaN(n) ? "—" : `${Number(n).toFixed(d)}%`;

export const fmtIDR = (n: number | null | undefined): string =>
  n == null || Number.isNaN(n) ? "—" : `Rp ${Number(n).toLocaleString("id-ID", { maximumFractionDigits: 0 })}`;

export function scoreColor(score: number): string {
  if (score >= 85) return "text-emerald-400";
  if (score >= 75) return "text-amber-400";
  if (score >= 60) return "text-orange-400";
  return "text-rose-400";
}

export function scoreBg(score: number): string {
  if (score >= 85) return "bg-emerald-500";
  if (score >= 75) return "bg-amber-500";
  if (score >= 60) return "bg-orange-500";
  return "bg-rose-500";
}

export const gradeColor: Record<Grade, string> = {
  CANDIDATE: "text-emerald-400 border-emerald-500/40 bg-emerald-500/10",
  WATCHLIST: "text-amber-400 border-amber-500/40 bg-amber-500/10",
  NO_TRADE: "text-rose-400 border-rose-500/40 bg-rose-500/10",
};

export const dirColor: Record<Direction, string> = {
  BUY: "text-emerald-400",
  SELL: "text-rose-400",
  HOLD: "text-slate-400",
  NO_TRADE: "text-slate-400",
};

export const trendColor: Record<TrendDir, string> = {
  bullish: "text-emerald-400",
  bearish: "text-rose-400",
  neutral: "text-slate-400",
};

export const validationColor: Record<string, string> = {
  pass: "text-emerald-400",
  fail: "text-rose-400",
  pending: "text-slate-500",
};
