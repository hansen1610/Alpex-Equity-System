"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { api, type EngineHealth, type Evaluation, type Ranking } from "../lib/api";
import { fmtPct, trendColor } from "../lib/format";
import { Badge, ErrorBanner, Panel, ScoreBar, Spinner, Stat } from "../components/ui";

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

export default function DashboardPage() {
  const [ready, setReady] = useState<{ ready: boolean; checks: Record<string, string> } | null>(null);
  const [engines, setEngines] = useState<Record<string, EngineHealth> | null>(null);
  const [rankings, setRankings] = useState<Ranking[] | null>(null);
  const [evaln, setEvaln] = useState<Evaluation | null>(null);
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

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold">Market Dashboard</h1>
          <p className="text-sm text-slate-500">IDX universe · rankings, AI decisions, system health (PRD §23)</p>
        </div>
        <div className="flex gap-2">
          <button
            disabled={!!busy}
            onClick={() => run("scan", () => api.scan("LQ45"))}
            className="rounded-md border border-[var(--border)] bg-[var(--panel)] px-3 py-1.5 text-sm hover:border-sky-500 disabled:opacity-50"
          >
            {busy === "scan" ? "Scanning…" : "Run Scan (LQ45)"}
          </button>
          <button
            disabled={!!busy}
            onClick={() => run("train", () => api.train(10))}
            className="rounded-md bg-sky-500/90 px-3 py-1.5 text-sm font-medium text-white hover:bg-sky-500 disabled:opacity-50"
          >
            {busy === "train" ? "Training…" : "Train Models"}
          </button>
        </div>
      </div>

      {err && <ErrorBanner message={err} />}

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat
          label="System Ready"
          value={ready ? (ready.ready ? "YES" : "NO") : "—"}
          valueClass={ready?.ready ? "text-emerald-400" : "text-rose-400"}
          sub={ready ? `db:${ready.checks.db} · redis:${ready.checks.redis}` : ""}
        />
        <Stat label="Engines OK" value={engines ? `${okCount}/${engineList.length}` : "—"} sub="implemented vs total" />
        <Stat
          label="Ranked Stocks"
          value={rankings ? rankings.length : "—"}
          sub={rankings && rankings[0] ? `top: ${rankings[0].symbol}` : "run a scan"}
        />
        <Stat
          label="Top Score"
          value={rankings && rankings[0] ? rankings[0].score.toFixed(0) : "—"}
          valueClass="text-sky-300"
          sub={rankings && rankings[0] ? rankings[0].trend_direction : ""}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel
          title="Top Ranked Stocks"
          sub="0-100 composite · click a row for the AI decision"
          className="lg:col-span-2"
          right={<button onClick={loadAll} className="text-xs text-slate-400 hover:text-white">refresh</button>}
        >
          {!rankings ? (
            <Spinner label="Loading rankings…" />
          ) : rankings.length === 0 ? (
            <p className="py-6 text-sm text-slate-500">
              No rankings yet. Click <b>Run Scan</b> (fetches LQ45 → features → rank).
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="text-xs uppercase text-slate-500">
                  <tr className="text-left">
                    <th className="py-2 pr-3">#</th>
                    <th className="py-2 pr-3">Symbol</th>
                    <th className="py-2 pr-3">Score</th>
                    <th className="py-2 pr-3">Trend</th>
                    <th className="py-2 pr-3">Components</th>
                  </tr>
                </thead>
                <tbody>
                  {rankings.map((r) => (
                    <tr key={r.symbol} className="border-t border-[var(--border)] hover:bg-[var(--panel-2)]">
                      <td className="py-2 pr-3 text-slate-500">{r.rank}</td>
                      <td className="py-2 pr-3">
                        <Link href={`/stock/${r.symbol}`} className="font-medium text-sky-300 hover:underline">
                          {r.symbol}
                        </Link>
                      </td>
                      <td className="py-2 pr-3"><ScoreBar score={r.score} /></td>
                      <td className={`py-2 pr-3 capitalize ${trendColor[r.trend_direction]}`}>{r.trend_direction}</td>
                      <td className="py-2 pr-3 text-xs text-slate-400">
                        {Object.entries(r.components)
                          .map(([k, v]) => `${k.split("_")[0]}:${v.toFixed(0)}`)
                          .join("  ")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Panel>

        <div className="space-y-6">
          <Panel title="System Health" sub="engine manifest">
            {!engines ? (
              <Spinner />
            ) : (
              <ul className="grid grid-cols-2 gap-1.5 text-xs">
                {engineList.map(([name, h]) => (
                  <li key={name} className="flex items-center justify-between gap-2 rounded bg-[var(--panel-2)] px-2 py-1">
                    <span className="truncate text-slate-300">{name}</span>
                    <Badge
                      className={
                        h.status === "ok"
                          ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-400"
                          : "border-slate-600 bg-slate-700/40 text-slate-400"
                      }
                    >
                      {h.status}
                    </Badge>
                  </li>
                ))}
              </ul>
            )}
          </Panel>

          <Panel title="Trade Performance" sub="sample trades (real trades = Phase 4)">
            {!evaln ? (
              <Spinner label="Computing metrics…" />
            ) : (
              <div className="grid grid-cols-2 gap-2 text-sm">
                <Metric label="Win Rate" value={fmtPct(evaln.win_rate)} ok={evaln.win_rate >= 50} />
                <Metric label="Profit Factor" value={evaln.profit_factor.toFixed(2)} ok={evaln.profit_factor >= 1.8} />
                <Metric label="Sharpe" value={evaln.sharpe_ratio.toFixed(2)} ok={evaln.sharpe_ratio >= 1.5} />
                <Metric label="Sortino" value={evaln.sortino_ratio.toFixed(2)} ok={evaln.sortino_ratio >= 1.5} />
                <Metric label="Max DD" value={fmtPct(evaln.max_drawdown * 100)} ok={evaln.max_drawdown < 0.1} />
                <Metric label="Trades" value={String(evaln.n_trades)} />
              </div>
            )}
          </Panel>
        </div>
      </div>

      <Panel title="Portfolio" sub="PRD §20 — lands in Phase 4 (paper execution + positions)">
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <Stat label="Portfolio Value" value="—" sub="Phase 4" />
          <Stat label="Cash" value="—" sub="Phase 4" />
          <Stat label="Open Positions" value="—" sub="Phase 4" />
          <Stat label="Exposure" value="—" sub="Phase 4" />
        </div>
      </Panel>
    </div>
  );
}

function Metric({ label, value, ok }: { label: string; value: string; ok?: boolean }) {
  return (
    <div className="rounded bg-[var(--panel-2)] px-3 py-2">
      <div className="text-[11px] uppercase text-slate-500">{label}</div>
      <div className={`font-semibold tabular-nums ${ok === undefined ? "text-slate-100" : ok ? "text-emerald-400" : "text-amber-400"}`}>
        {value}
      </div>
    </div>
  );
}
