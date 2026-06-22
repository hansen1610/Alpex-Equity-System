"use client";

import { createContext, useCallback, useContext, useState, type ReactNode } from "react";

export type Locale = "id" | "en";

// ── Translation dictionary ──────────────────────────────────────
const dict: Record<string, Record<Locale, string>> = {
  // Nav / header
  "nav.dashboard": { id: "Dashboard", en: "Dashboard" },
  "nav.settings": { id: "Pengaturan", en: "Settings" },
  "nav.api": { id: "API", en: "API" },
  "nav.search_placeholder": { id: "Cari simbol mis. BBCA", en: "Search symbol e.g. BBCA" },
  "brand.paper": { id: "IDX · SIMULASI", en: "IDX · PAPER" },

  // Dashboard — stats
  "dash.title": { id: "Dashboard Pasar", en: "Market Dashboard" },
  "dash.subtitle": { id: "Universe IDX · ranking, keputusan AI, kesehatan sistem", en: "IDX universe · rankings, AI decisions, system health" },
  "stat.system": { id: "Status Sistem", en: "System Status" },
  "stat.engines": { id: "Kesehatan Engine", en: "Engine Health" },
  "stat.ranked": { id: "Saham Direking", en: "Ranked Stocks" },
  "stat.top_score": { id: "Skor Tertinggi", en: "Top Score" },
  "stat.ready": { id: "SIAP", en: "READY" },
  "stat.yes": { id: "YA", en: "YES" },
  "stat.no": { id: "TIDAK", en: "NO" },
  "stat.ok_short": { id: "OK", en: "OK" },

  // Dashboard — actions
  "btn.scan": { id: "Scan (LQ45)", en: "Run Scan (LQ45)" },
  "btn.scanning": { id: "Memindai…", en: "Scanning…" },
  "btn.train": { id: "Latih Model", en: "Train Models" },
  "btn.training": { id: "Melatih…", en: "Training…" },
  "btn.refresh": { id: "segarkan", en: "refresh" },
  "btn.analyze_sentiment": { id: "Analisis Sentimen", en: "Analyze Sentiment" },
  "btn.analyzing": { id: "Menganalisis…", en: "Analyzing…" },

  // Dashboard — panels
  "panel.rankings": { id: "Saham Teratas", en: "Top Ranked Stocks" },
  "panel.health": { id: "Kesehatan Sistem", en: "System Health" },
  "panel.performance": { id: "Performa Trading", en: "Trade Performance" },
  "panel.portfolio": { id: "Portofolio", en: "Portfolio" },
  "panel.trades": { id: "Riwayat Transaksi", en: "Trade History" },
  "panel.market_intel": { id: "Intelijen Pasar", en: "Market Intelligence" },
  "panel.sentiment": { id: "Sentimen Berita", en: "News Sentiment" },

  // Dashboard — table headers
  "th.symbol": { id: "Simbol", en: "Symbol" },
  "th.score": { id: "Skor", en: "Score" },
  "th.trend": { id: "Tren", en: "Trend" },
  "th.components": { id: "Komponen", en: "Components" },

  // Dashboard — portfolio labels
  "port.value": { id: "Nilai Portofolio", en: "Portfolio Value" },
  "port.cash": { id: "Kas", en: "Cash" },
  "port.positions": { id: "Posisi Terbuka", en: "Open Positions" },
  "port.exposure": { id: "Eksposur", en: "Exposure" },
  "port.pnl": { id: "Keuntungan/Rugi", en: "PnL" },
  "port.pnl_pct": { id: "K/R %", en: "PnL %" },
  "port.market_value": { id: "Nilai Pasar", en: "Market Value" },
  "port.cost": { id: "Modal Dasar", en: "Cost Basis" },

  // Dashboard — market intel
  "mi.index_trend": { id: "Tren Indeks", en: "Index Trend" },
  "mi.advancers": { id: "Naik", en: "Advancers" },
  "mi.decliners": { id: "Turun", en: "Decliners" },
  "mi.bullish_pct": { id: "% Bullish", en: "Bullish %" },
  "mi.sector_rotation": { id: "Rotasi Sektor (5 teratas)", en: "Sector Rotation (top 5)" },

  // Dashboard — sentiment
  "sent.bullish": { id: "Bullish", en: "Bullish" },
  "sent.bearish": { id: "Bearish", en: "Bearish" },
  "sent.neutral": { id: "Netral", en: "Neutral" },
  "sent.confidence": { id: "Keyakinan", en: "Confidence" },
  "sent.placeholder": { id: "Tempel headline berita (satu per baris)", en: "Paste news headlines (one per line)" },

  // Dashboard — messages
  "msg.loading_rankings": { id: "Memuat ranking…", en: "Loading rankings…" },
  "msg.no_rankings": { id: "Belum ada ranking. Klik Scan.", en: "No rankings yet. Click Run Scan." },
  "msg.loading_metrics": { id: "Menghitung metrik…", en: "Computing metrics…" },
  "msg.no_market": { id: "Jalankan scan untuk data pasar…", en: "Run a scan for market data…" },
  "msg.no_trades": { id: "Belum ada transaksi paper. Analisis saham lalu eksekusi.", en: "No paper trades yet. Analyze a stock then execute." },

  // Stock detail — panels
  "stock.decision": { id: "Keputusan AI", en: "AI Decision" },
  "stock.decision_sub": { id: "Semua validasi harus lolos sebelum entry", en: "All validations must pass before entry" },
  "stock.consensus": { id: "Konsensus", en: "Consensus" },
  "stock.consensus_sub": { id: "Minimal 3 model setuju", en: "Min 3 models agree" },
  "stock.predictions": { id: "Prediksi Model", en: "Model Predictions" },
  "stock.predictions_sub": { id: "Suara per model", en: "Per-model vote" },
  "stock.regime": { id: "Rezim Pasar", en: "Market Regime" },
  "stock.fibonacci": { id: "Setup Fibonacci", en: "Fibonacci Setup" },
  "stock.composite": { id: "Sinyal Komposit", en: "Composite Signal" },

  // Stock detail — labels
  "lbl.action": { id: "Aksi", en: "Action" },
  "lbl.direction": { id: "Arah", en: "Direction" },
  "lbl.grade": { id: "Grade", en: "Grade" },
  "lbl.confidence": { id: "Keyakinan", en: "Confidence" },
  "lbl.validations": { id: "Validasi", en: "Validations" },
  "lbl.reasons": { id: "Alasan", en: "Reasons" },
  "lbl.agree": { id: "Setuju", en: "Agree" },
  "lbl.entry": { id: "Entry", en: "Entry" },
  "lbl.stop_loss": { id: "Stop Loss", en: "Stop Loss" },
  "lbl.risk_reward": { id: "Risk : Reward", en: "Risk : Reward" },

  // Settings
  "settings.title": { id: "Pengaturan", en: "Settings" },
  "settings.desc": { id: "Sesuaikan parameter risk, konsensus, keputusan, dan modal. Berlaku langsung tanpa restart.", en: "Customize parameters. Values apply instantly to new decisions — no restart needed." },
  "settings.saved": { id: "Tersimpan — keputusan baru akan menggunakan nilai ini.", en: "Saved — new decisions will use these values." },
  "settings.loading": { id: "Memuat pengaturan…", en: "Loading settings…" },
  "settings.save": { id: "Simpan", en: "Save Settings" },
  "settings.saving": { id: "Menyimpan…", en: "Saving…" },
  "settings.enabled": { id: "Aktif", en: "Enabled" },
  "settings.disabled": { id: "Nonaktif", en: "Disabled" },
  "settings.range": { id: "Rentang", en: "Range" },

  // Footer
  "footer.notice": { id: "Simulasi trading sampai validasi 60 hari (PRD §26).", en: "Paper-trading only until the 60-day validation gate (PRD §26)." },

  // Generic
  "generic.loading": { id: "Memuat…", en: "Loading…" },
  "generic.unavailable": { id: "Tidak tersedia — data terbatas atau throttled.", en: "Unavailable — provider throttled or no data." },
  "generic.partial_decision": { id: "Keputusan parsial — beberapa validasi masih pending sampai fase berikutnya.", en: "Partial decision — some validations are pending until later phases." },
  "generic.analyzing": { id: "Menganalisis", en: "Analyzing" },
};

// ── GEO detection ───────────────────────────────────────────────
function detectLocale(): Locale {
  if (typeof window === "undefined") return "id"; // SSR default
  const saved = localStorage.getItem("alpex-locale");
  if (saved === "id" || saved === "en") return saved;
  // Auto-detect from browser language (GEO)
  return navigator.language?.toLowerCase().startsWith("id") ? "id" : "en";
}

// ── Context ─────────────────────────────────────────────────────
interface LocaleCtx {
  locale: Locale;
  setLocale: (l: Locale) => void;
  toggle: () => void;
  t: (key: string) => string;
}

const Ctx = createContext<LocaleCtx | null>(null);

export function LocaleProvider({ children }: { children: ReactNode }) {
  const [locale, setLocaleState] = useState<Locale>("id"); // default before hydration

  // Hydrate from localStorage on mount (client-only)
  useState(() => {
    if (typeof window !== "undefined") {
      setLocaleState(detectLocale());
    }
  });

  const setLocale = useCallback((l: Locale) => {
    localStorage.setItem("alpex-locale", l);
    setLocaleState(l);
  }, []);

  const toggle = useCallback(() => {
    setLocale(locale === "id" ? "en" : "id");
  }, [locale, setLocale]);

  const t = useCallback(
    (key: string) => dict[key]?.[locale] ?? dict[key]?.en ?? key,
    [locale],
  );

  return <Ctx.Provider value={{ locale, setLocale, toggle, t }}>{children}</Ctx.Provider>;
}

export function useLocale(): LocaleCtx {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useLocale must be used within LocaleProvider");
  return ctx;
}

// ── Bilingual label helpers ─────────────────────────────────────
// For dynamic values (grades, directions, etc.) — returns the right language
export function L(map: Record<string, Record<Locale, string>>, key: string, locale: Locale): string {
  return map[key]?.[locale] ?? map[key]?.en ?? key;
}

// Bilingual maps for the most common dynamic tokens
export const gradeLabelBi: Record<string, Record<Locale, string>> = {
  NO_TRADE: { id: "Tidak Trading", en: "No Trade" },
  WATCHLIST: { id: "Pantauan", en: "Watchlist" },
  CANDIDATE: { id: "Kandidat", en: "Candidate" },
};

export const dirLabelBi: Record<string, Record<Locale, string>> = {
  BUY: { id: "Beli", en: "Buy" },
  SELL: { id: "Jual", en: "Sell" },
  HOLD: { id: "Tahan", en: "Hold" },
  NO_TRADE: { id: "Tidak Trading", en: "No Trade" },
};

export const actionLabelBi: Record<string, Record<Locale, string>> = {
  TRADE: { id: "Trading", en: "Trade" },
  NO_TRADE: { id: "Tidak Trading", en: "No Trade" },
};

export const trendLabelBi: Record<string, Record<Locale, string>> = {
  bullish: { id: "Bullish", en: "Bullish" },
  bearish: { id: "Bearish", en: "Bearish" },
  neutral: { id: "Netral", en: "Neutral" },
};
