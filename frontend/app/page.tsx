"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { api, type EngineHealth, type Evaluation, type MarketAssessment, type Portfolio, type Ranking, type SentimentResult, type TradeRow } from "../lib/api";
import { fmtIDR } from "../lib/format";
import { engineLabel, engineStatusLabel, trendLabel } from "../lib/labels";
import { useLocale } from "../lib/i18n";
import { Badge, ErrorBanner, Spinner } from "../components/ui";

const SAMPLE_TRADES = [
  { pnl_fraction: 0.032, rr: 3.1 },
  { pnl_fraction: -0.011, rr: 0 },
  { pnl_fraction: 0.018, rr: 2.2 },
  { pnl_fraction: 0.024, rr: 2.8 },
  { pnl_fraction: -0.008, rr: 0 },
  { pnl_fraction: 0.015, rr: 1.9 },
  { pnl_fraction: -0.014, rr: 0 },
  { pnl_fraction: 0.029, rr: 2.6 },
];

function scoreBarClass(score: number): string {
  if (score >= 85) return "bg-emerald-500";
  if (score >= 75) return "bg-amber-500";
  if (score >= 60) return "bg-orange-500";
  return "bg-rose-500";
}
function scoreTextClass(score: number): string {
  if (score >= 85) return "text-emerald-400";
  if (score >= 75) return "text-amber-400";
  if (score >= 60) return "text-orange-400";
  return "text-rose-400";
}
function dotClass(v: number): string {
  if (v >= 75) return "bg-emerald-500";
  if (v >= 60) return "bg-amber-500";
  return "bg-rose-500";
}
function trendIcon(t: string): string {
  return t === "bullish" ? "trending_up" : t === "bearish" ? "trending_down" : "trending_flat";
}

export default function DashboardPage() {
  const { t } = useLocale();
  const [ready, setReady] = useState<{ ready: boolean; checks: Record<string, string> } | null>(null);
  const [engines, setEngines] = useState<Record<string, EngineHealth> | null>(null);
  const [rankings, setRankings] = useState<Ranking[] | null>(null);
  const [evaln, setEvaln] = useState<Evaluation | null>(null);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [trades, setTrades] = useState<TradeRow[] | null>(null);
  const [market, setMarket] = useState<MarketAssessment | null>(null);
  const [sentInput, setSentInput] = useState("");
  const [sentResult, setSentResult] = useState<SentimentResult | null>(null);
  const [sentBusy, setSentBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    try {
      const [r, e, rk] = await Promise.all([api.healthReady(), api.engines(), api.rankings(20).catch(() => [])]);
      setReady(r);
      setEngines(e.engines);
      setRankings(rk);
      setErr(null);
      api.evaluate(SAMPLE_TRADES).then(setEvaln).catch(() => {});
      api.portfolio().then(setPortfolio).catch(() => {});
      api.trades(20).then(setTrades).catch(() => {});
      api.market().then(setMarket).catch(() => {});
    } catch (exc) {
      setErr(String(exc instanceof Error ? exc.message : exc));
    }
  }, []);

  useEffect(() => {
    // Initial data fetch — state updates happen after `await` inside loadAll.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void loadAll();
  }, [loadAll]);

  async function run(task: string, fn: () => Promise<unknown>) {
    setBusy(task);
    try {
      await fn();
      await loadAll();
    } catch (exc) {
      setErr(String(exc instanceof Error ? exc.message : exc));
    } finally {
      setBusy(null);
    }
  }

  const engineList = engines ? Object.entries(engines) : [];
  const okCount = engineList.filter(([, h]) => h.status === "ok").length;
  const top = rankings && rankings[0];

  return (
    <div>
      <div className="flex flex-col gap-6">
        {err && <ErrorBanner message={err} />}

        {/* Row: stats + actions */}
        <div className="flex flex-col items-stretch justify-between gap-4 lg:flex-row lg:items-center">
          <div className="grid flex-1 grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard label="System Status" glow="emerald">
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.8)]" />
                <span className="font-mono text-sm font-bold text-emerald-400">
                  READY = {ready ? (ready.ready ? "YES" : "NO") : "…"}
                </span>
              </div>
              <span className="mt-1 font-mono text-[10px] text-slate-400">
                {ready ? `(db:${ready.checks.db} · redis:${ready.checks.redis})` : ""}
              </span>
            </StatCard>

            <StatCard label="Engine Health" glow="amber">
              <div className="flex items-baseline gap-1">
                <span className="font-mono text-lg font-bold tabular-nums text-amber-400">{engines ? okCount : "—"}</span>
                <span className="font-mono text-sm text-slate-400">/{engineList.length || 14} OK</span>
              </div>
              <div className="mt-1 h-1 w-full overflow-hidden rounded bg-surface-container">
                <div className="h-full bg-amber-500 transition-all" style={{ width: `${engineList.length ? (okCount / engineList.length) * 100 : 0}%` }} />
              </div>
            </StatCard>

            <StatCard label="Ranked Stocks" glow="sky">
              <span className="font-mono text-lg font-bold tabular-nums text-on-surface">
                {rankings ? rankings.length : "—"}
              </span>
              <span className="mt-1 font-mono text-[10px] text-slate-400">
                Top: {top ? <span className="text-sky-400">{top.symbol}</span> : "run a scan"}
              </span>
            </StatCard>

            <StatCard label="Top Score" glow="rose">
              <span className={`font-mono text-lg font-bold tabular-nums ${top ? scoreTextClass(top.score) : "text-slate-400"}`}>
                {top ? top.score.toFixed(0) : "—"}
              </span>
              <div className="mt-1 flex items-center gap-1">
                {top && (
                  <>
                    <span className={`material-symbols-outlined text-[10px] ${top.trend_direction === "bullish" ? "text-emerald-500" : top.trend_direction === "bearish" ? "text-rose-500" : "text-slate-500"}`}>
                      {trendIcon(top.trend_direction)}
                    </span>
                    <span className={`font-mono text-[10px] uppercase ${top.trend_direction === "bullish" ? "text-emerald-400" : top.trend_direction === "bearish" ? "text-rose-400" : "text-slate-400"}`}>
                      {trendLabel[top.trend_direction] ?? top.trend_direction}
                    </span>
                  </>
                )}
              </div>
            </StatCard>
          </div>

          <div className="flex gap-3">
            <button
              disabled={!!busy}
              onClick={() => run("scan", () => api.scan("LQ45"))}
              className="flex items-center gap-2 rounded-md border border-outline-variant bg-surface px-4 py-2 font-mono text-xs uppercase tracking-wider text-on-surface transition-colors hover:bg-surface-variant disabled:opacity-50"
            >
              <span className="material-symbols-outlined text-sm">radar</span>
              {busy === "scan" ? t("btn.scanning") : t("btn.scan")}
            </button>
            <button
              disabled={!!busy}
              onClick={() => run("train", () => api.train(10))}
              className="flex items-center gap-2 rounded-md bg-sky-500 px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider text-slate-900 shadow-[0_0_15px_rgba(14,165,233,0.3)] transition-colors hover:bg-sky-400 disabled:opacity-50"
            >
              <span className="material-symbols-outlined text-sm">model_training</span>
              {busy === "train" ? t("btn.training") : t("btn.train")}
            </button>
          </div>
        </div>

        {/* Main grid */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* Rankings table */}
          <div className="lg:col-span-2">
            <div className="flex h-full flex-col overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
              <div className="flex items-center justify-between border-b border-outline-variant/50 bg-surface-variant/60 p-4">
                <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                  <span className="material-symbols-outlined text-sm text-primary">format_list_numbered</span>
                  {t("panel.rankings")}
                </h2>
                <button onClick={loadAll} className="font-mono text-xs text-on-surface-variant transition-colors hover:text-primary">
                  refresh
                </button>
              </div>
              {!rankings ? (
                <Spinner label="Loading rankings…" />
              ) : rankings.length === 0 ? (
                <p className="p-6 text-sm text-slate-400">
                  No rankings yet. Click <b className="text-sky-400">Run Scan</b> (fetches LQ45 → features → rank).
                </p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full border-collapse text-left">
                    <thead>
                      <tr className="border-b border-outline-variant/50 bg-surface/30 font-mono text-[10px] uppercase text-on-surface-variant">
                        <th className="w-12 px-4 py-3 text-center font-normal">#</th>
                        <th className="px-4 py-3 font-normal">Symbol</th>
                        <th className="px-4 py-3 font-normal">Score</th>
                        <th className="px-4 py-3 font-normal">Trend</th>
                        <th className="px-4 py-3 font-normal">Components</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-outline-variant/30 font-mono text-sm">
                      {rankings.map((r) => (
                        <tr key={r.symbol} className="group transition-colors hover:bg-surface-variant/50">
                          <td className="px-4 py-3 text-center text-slate-500">{r.rank}</td>
                          <td className="px-4 py-3">
                            <Link href={`/stock/${r.symbol}`} className="font-bold text-sky-400 hover:underline">
                              {r.symbol}
                            </Link>
                          </td>
                          <td className="px-4 py-3">
                            <div className="flex items-center gap-3">
                              <span className={`w-6 tabular-nums ${scoreTextClass(r.score)}`}>{r.score.toFixed(0)}</span>
                              <div className="h-1.5 w-24 overflow-hidden rounded-full bg-surface-container">
                                <div className={`h-full ${scoreBarClass(r.score)}`} style={{ width: `${r.score}%` }} />
                              </div>
                            </div>
                          </td>
                          <td className="px-4 py-3">
                            <span className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-[10px] font-bold uppercase ${
                              r.trend_direction === "bullish"
                                ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
                                : r.trend_direction === "bearish"
                                ? "border-rose-500/20 bg-rose-500/10 text-rose-400"
                                : "border-slate-500/20 bg-slate-500/10 text-slate-400"
                            }`}>
                              <span className="material-symbols-outlined text-[10px]">{trendIcon(r.trend_direction)}</span>
                              {trendLabel[r.trend_direction] ?? r.trend_direction}
                            </span>
                          </td>
                          <td className="flex gap-1 px-4 py-3">
                            {Object.values(r.components).map((v, i) => (
                              <span key={i} className={`h-2 w-2 rounded-full ${dotClass(v)}`} title={`${v.toFixed(0)}`} />
                            ))}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>

          {/* Right column */}
          <div className="flex flex-col gap-6">
            <div className="overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
              <div className="border-b border-outline-variant/50 bg-surface-variant/60 p-3">
                <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                  <span className="material-symbols-outlined text-sm text-amber-500">memory</span>
                  {t("panel.health")}
                </h2>
              </div>
              <div className="grid max-h-[300px] grid-cols-2 gap-2 overflow-y-auto p-3">
                {!engines ? (
                  <Spinner />
                ) : (
                  engineList.map(([name, h]) => (
                    <div key={name} className="flex items-center justify-between rounded border border-outline-variant/30 bg-surface/50 p-1.5">
                      <span className={`truncate pr-2 font-mono text-[10px] ${h.status === "ok" ? "text-on-surface-variant" : "text-slate-500"}`} title={engineLabel[name] ?? name}>
                        {engineLabel[name] ?? name}
                      </span>
                      <span className={`rounded border px-1.5 py-0.5 font-mono text-[9px] font-bold uppercase ${
                        h.status === "ok"
                          ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
                          : "border-slate-500/20 bg-slate-500/10 text-slate-400"
                      }`}>
                        {engineStatusLabel(h.status)}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="flex flex-1 flex-col overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
              <div className="flex items-center justify-between border-b border-outline-variant/50 bg-surface-variant/60 p-3">
                <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                  <span className="material-symbols-outlined text-sm text-primary">monitoring</span>
                  {t("panel.performance")}
                </h2>
                <span className="rounded border border-outline-variant bg-surface px-1.5 py-0.5 font-mono text-[9px] uppercase text-slate-400">Sample</span>
              </div>
              {!evaln ? (
                <Spinner label="Computing metrics…" />
              ) : (
                <div className="grid grid-cols-2 gap-x-2 gap-y-4 p-4">
                  <Metric label="Win Rate" value={`${evaln.win_rate.toFixed(1)}%`} tone={evaln.win_rate >= 50 ? "emerald" : "rose"} />
                  <Metric label="Profit Factor" value={evaln.profit_factor.toFixed(2)} tone={evaln.profit_factor >= 1.8 ? "emerald" : "amber"} />
                  <Metric label="Sharpe" value={evaln.sharpe_ratio.toFixed(2)} tone={evaln.sharpe_ratio >= 1.5 ? "emerald" : "neutral"} />
                  <Metric label="Sortino" value={evaln.sortino_ratio.toFixed(2)} tone={evaln.sortino_ratio >= 1.5 ? "emerald" : "neutral"} />
                  <Metric label="Max DD" value={`${(evaln.max_drawdown * 100).toFixed(1)}%`} tone={evaln.max_drawdown < 0.1 ? "emerald" : "rose"} />
                  <Metric label="Trades" value={String(evaln.n_trades)} tone="neutral" />
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Portfolio (Phase 4 — live) */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="relative overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/30 p-4 backdrop-blur-md lg:col-span-2">
            <div className="absolute -left-24 -top-24 h-48 w-48 rounded-full bg-primary/5 blur-3xl" />
            <div className="relative z-10 mb-4 flex items-center justify-between">
              <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                <span className="material-symbols-outlined text-sm text-primary">account_balance_wallet</span>
                {t("panel.portfolio")}
              </h2>
              <Badge className="border-outline-variant bg-surface font-mono text-slate-400">PAPER</Badge>
            </div>
            <div className="relative z-10 grid grid-cols-2 gap-3 sm:grid-cols-4">
              <PStat label="Portfolio Value" value={portfolio ? fmtIDR(portfolio.portfolio_value) : "—"} />
              <PStat label="Cash" value={portfolio ? fmtIDR(portfolio.cash) : "—"} />
              <PStat label="Open Positions" value={portfolio ? String(portfolio.open_positions) : "—"} />
              <PStat
                label="Exposure"
                value={portfolio ? `${portfolio.exposure_pct.toFixed(1)}%` : "—"}
                tone={portfolio && portfolio.exposure_pct > 20 ? "rose" : "neutral"}
              />
              <PStat label="PnL" value={portfolio ? fmtIDR(portfolio.pnl) : "—"} tone={portfolio ? (portfolio.pnl >= 0 ? "emerald" : "rose") : "neutral"} />
              <PStat label="PnL %" value={portfolio ? `${portfolio.pnl_pct.toFixed(2)}%` : "—"} tone={portfolio ? (portfolio.pnl_pct >= 0 ? "emerald" : "rose") : "neutral"} />
              <PStat label="Market Value" value={portfolio ? fmtIDR(portfolio.market_value) : "—"} />
              <PStat label="Cost Basis" value={portfolio ? fmtIDR(portfolio.cost_basis) : "—"} />
            </div>
            {portfolio && portfolio.positions.length > 0 && (
              <div className="relative z-10 mt-4 overflow-x-auto">
                <table className="w-full border-collapse text-left font-mono text-xs">
                  <thead>
                    <tr className="text-[10px] uppercase text-on-surface-variant">
                      <th className="px-2 py-1 font-normal">Symbol</th>
                      <th className="px-2 py-1 font-normal">Qty</th>
                      <th className="px-2 py-1 font-normal">Avg</th>
                      <th className="px-2 py-1 font-normal">Last</th>
                      <th className="px-2 py-1 font-normal">uPnL</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-outline-variant/30">
                    {portfolio.positions.map((p) => (
                      <tr key={p.symbol}>
                        <td className="px-2 py-1 text-sky-400">{p.symbol}</td>
                        <td className="px-2 py-1 tabular-nums">{p.qty}</td>
                        <td className="px-2 py-1 tabular-nums">{p.avg_price.toFixed(0)}</td>
                        <td className="px-2 py-1 tabular-nums">{p.last_price != null ? p.last_price.toFixed(0) : "—"}</td>
                        <td className={`px-2 py-1 tabular-nums ${p.unrealized_pnl == null ? "text-slate-500" : p.unrealized_pnl >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                          {p.unrealized_pnl != null ? fmtIDR(p.unrealized_pnl) : "—"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Recent trades */}
          <div className="overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
            <div className="border-b border-outline-variant/50 bg-surface-variant/60 p-3">
              <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                <span className="material-symbols-outlined text-sm text-primary">receipt_long</span>
                {t("panel.trades")}
              </h2>
            </div>
            <div className="max-h-[320px] overflow-y-auto p-2 font-mono text-xs">
              {!trades || trades.length === 0 ? (
                <p className="p-3 text-slate-500">No paper trades yet. Analyze a stock then execute.</p>
              ) : (
                trades.map((t, i) => (
                  <div key={i} className="flex items-center justify-between gap-2 rounded px-2 py-1.5 hover:bg-surface/50">
                    <span className={`rounded border px-1.5 py-0.5 text-[9px] font-bold ${t.side === "BUY" ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400" : "border-rose-500/20 bg-rose-500/10 text-rose-400"}`}>{t.side}</span>
                    <Link href={`/stock/${t.symbol}`} className="text-sky-400 hover:underline">{t.symbol}</Link>
                    <span className="tabular-nums text-slate-300">{t.qty}</span>
                    <span className="tabular-nums text-slate-500">@{t.price.toFixed(0)}</span>
                    <span className={`tabular-nums ${t.realized_pnl >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                      {t.realized_pnl !== 0 ? fmtIDR(t.realized_pnl) : "—"}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Market Intelligence + Sentiment */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
            <div className="border-b border-outline-variant/50 bg-surface-variant/60 p-3">
              <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                <span className="material-symbols-outlined text-sm text-primary">analytics</span>
                {t("panel.market_intel")}
              </h2>
            </div>
            {!market ? (
              <Spinner label="Run a scan for market data…" />
            ) : (
              <div className="p-4 space-y-3">
                <div className="flex items-center gap-3">
                  <span className="text-xs uppercase text-slate-500">Index Trend</span>
                  <span className={`rounded border px-2 py-0.5 text-xs font-bold ${
                    market.index_trend === "bullish" ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-400"
                    : market.index_trend === "bearish" ? "border-rose-500/30 bg-rose-500/10 text-rose-400"
                    : "border-slate-500/30 bg-slate-500/10 text-slate-400"}`}>
                    {trendLabel[market.index_trend] ?? market.index_trend}
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-sm">
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Advancers</div>
                    <div className="font-mono text-lg font-bold text-emerald-400 tabular-nums">{market.breadth.advancers}</div>
                  </div>
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Decliners</div>
                    <div className="font-mono text-lg font-bold text-rose-400 tabular-nums">{market.breadth.decliners}</div>
                  </div>
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Bullish %</div>
                    <div className="font-mono text-lg font-bold text-sky-400 tabular-nums">{market.breadth.bullish_pct.toFixed(0)}%</div>
                  </div>
                </div>
                {market.sector_rotation.length > 0 && (
                  <div>
                    <div className="mb-1 text-[10px] uppercase text-slate-500">Sector Rotation (top 5)</div>
                    <div className="space-y-1">
                      {market.sector_rotation.slice(0, 5).map((s) => (
                        <div key={s.sector} className="flex items-center gap-2">
                          <span className="w-28 truncate text-xs capitalize text-slate-300">{s.sector.replace(/_/g, " ")}</span>
                          <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-700">
                            <div className="h-full bg-sky-500" style={{ width: `${s.avg_score}%` }} />
                          </div>
                          <span className="w-8 text-right text-xs tabular-nums text-slate-400">{s.avg_score.toFixed(0)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* News Sentiment */}
          <div className="overflow-hidden rounded-xl border border-outline-variant/50 bg-surface-variant/40 shadow-lg shadow-black/20 backdrop-blur-sm">
            <div className="border-b border-outline-variant/50 bg-surface-variant/60 p-3">
              <h2 className="flex items-center gap-2 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">
                <span className="material-symbols-outlined text-sm text-primary">newspaper</span>
                {t("panel.sentiment")}
              </h2>
            </div>
            <div className="p-4 space-y-3">
              <textarea
                value={sentInput}
                onChange={(e) => setSentInput(e.target.value)}
                placeholder="Paste news headlines (one per line), e.g.&#10;BBCA laba naik rekor&#10;Emiten anjlok, rugi besar"
                rows={4}
                className="w-full rounded-md border border-[var(--border)] bg-[var(--panel-2)] px-3 py-2 text-sm text-slate-100 outline-none placeholder:text-slate-600 focus:border-sky-500"
              />
              <button
                disabled={sentBusy || !sentInput.trim()}
                onClick={async () => {
                  setSentBusy(true);
                  try {
                    const texts = sentInput.trim().split("\n").filter(Boolean);
                    const res = await api.sentiment(texts);
                    setSentResult(res);
                  } catch (e) { setSentResult({ bullish: 0, bearish: 0, neutral: 100, confidence: 0, n_items: 0, status: "error", reason: String(e) }); }
                  finally { setSentBusy(false); }
                }}
                className="rounded-md border border-outline-variant bg-surface px-4 py-2 font-mono text-xs uppercase tracking-wider text-on-surface transition-colors hover:bg-surface-variant disabled:opacity-50"
              >
                {sentBusy ? "Analyzing…" : "Analyze Sentiment"}
              </button>
              {sentResult && (
                <div className="grid grid-cols-4 gap-2 text-sm">
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Bullish</div>
                    <div className="font-mono text-lg font-bold text-emerald-400 tabular-nums">{sentResult.bullish.toFixed(0)}%</div>
                  </div>
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Bearish</div>
                    <div className="font-mono text-lg font-bold text-rose-400 tabular-nums">{sentResult.bearish.toFixed(0)}%</div>
                  </div>
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Neutral</div>
                    <div className="font-mono text-lg font-bold text-slate-400 tabular-nums">{sentResult.neutral.toFixed(0)}%</div>
                  </div>
                  <div className="rounded bg-surface/50 p-2">
                    <div className="text-[10px] uppercase text-slate-500">Confidence</div>
                    <div className="font-mono text-lg font-bold text-sky-400 tabular-nums">{sentResult.confidence.toFixed(0)}%</div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, glow, children }: { label: string; glow: "emerald" | "amber" | "sky" | "rose"; children: React.ReactNode }) {
  const glowBg = { emerald: "bg-emerald-500/10", amber: "bg-amber-500/10", sky: "bg-sky-500/10", rose: "bg-rose-500/10" }[glow];
  return (
    <div className="group relative flex flex-col gap-1 overflow-hidden rounded-lg border border-outline-variant/50 bg-surface-variant/50 p-3 backdrop-blur-sm">
      <div className={`absolute right-0 top-0 h-16 w-16 rounded-bl-full blur-xl transition-colors ${glowBg}`} />
      <span className="font-mono text-[10px] uppercase tracking-wider text-on-surface-variant">{label}</span>
      <div className="relative z-10 flex flex-col">{children}</div>
    </div>
  );
}

function Metric({ label, value, tone }: { label: string; value: string; tone: "emerald" | "rose" | "amber" | "neutral" }) {
  const cls = { emerald: "text-emerald-400", rose: "text-rose-400", amber: "text-amber-400", neutral: "text-on-surface" }[tone];
  return (
    <div className="flex flex-col">
      <span className="font-mono text-[10px] uppercase text-on-surface-variant">{label}</span>
      <span className={`font-mono text-lg font-bold tabular-nums ${cls}`}>{value}</span>
    </div>
  );
}

function PStat({ label, value, tone = "neutral" }: { label: string; value: string; tone?: "emerald" | "rose" | "neutral" }) {
  const cls = { emerald: "text-emerald-400", rose: "text-rose-400", neutral: "text-on-surface" }[tone];
  return (
    <div className="rounded-lg border border-outline-variant/40 bg-surface/40 p-3">
      <div className="font-mono text-[10px] uppercase tracking-wider text-slate-500">{label}</div>
      <div className={`mt-1 font-mono text-base font-bold tabular-nums ${cls}`}>{value}</div>
    </div>
  );
}
