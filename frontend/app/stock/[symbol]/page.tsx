"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api, type DecisionBundle, type FeatureVector, type FibSetup } from "../../../lib/api";
import { useLocale } from "../../../lib/i18n";
import { dirColor, fmt, fmtIDR, fmtPct, gradeColor, validationColor } from "../../../lib/format";
import {
  actionLabel,
  dirLabel,
  fibComponentLabel,
  gradeLabel,
  humanize,
  humanizeReason,
  modelLabel,
  ratingLabel,
  structureLabel,
  validationLabel,
  validationStatusLabel,
  volumeStateLabel,
} from "../../../lib/labels";
import { Badge, ErrorBanner, Panel, Spinner, Stat } from "../../../components/ui";

export default function StockPage() {
  const { t } = useLocale();
  const params = useParams<{ symbol: string }>();
  const symbol = params.symbol;
  const [bundle, setBundle] = useState<{
    symbol: string;
    decision: DecisionBundle | null;
    features: FeatureVector | null;
    fib: FibSetup | null;
    err: string | null;
  }>({ symbol: "", decision: null, features: null, fib: null, err: null });

  useEffect(() => {
    let alive = true;
    (async () => {
      const [d, f, fb] = await Promise.all([
        api.decision(symbol).catch((e) => ({ error: e })),
        api.features(symbol).catch((e) => ({ error: e })),
        api.fib(symbol).catch((e) => ({ error: e })),
      ]);
      if (!alive) return;
      setBundle({
        symbol,
        decision: d && "error" in d ? null : (d as DecisionBundle),
        features: f && "error" in f ? null : (f as FeatureVector),
        fib: fb && "error" in fb ? null : (fb as FibSetup),
        err: d && "error" in d ? String((d as { error: unknown }).error) : null,
      });
    })();
    return () => {
      alive = false;
    };
  }, [symbol]);

  if (bundle.symbol !== symbol) return <Spinner label={`${t("generic.analyzing")} ${symbol}…`} />;
  const decision = bundle.decision;
  const features = bundle.features;
  const fib = bundle.fib;
  const err = bundle.err;
  const dec = decision?.decision;

  return (
    <div className="space-y-6">
      <div className="flex items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold">{symbol}</h1>
          <p className="text-sm text-slate-500">
            Close {features ? fmtIDR(features.close) : "—"} ·{" "}
            {structureLabel[features?.market_structure ?? ""] ?? "—"} · Tier {features?.data_tier ?? "—"} (yfinance = Tier 3, unverified)
          </p>
        </div>
        {dec && (
          <Badge className={gradeColor[dec.grade]}>
            {dec.action} · {dec.grade}
          </Badge>
        )}
      </div>

      {err && <ErrorBanner message={`Decision: ${err}`} />}

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title={t("stock.decision")} sub={t("stock.decision_sub")} className="lg:col-span-2">
          {dec ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <Stat label={t("lbl.action")} value={actionLabel[dec.action] ?? dec.action} valueClass={dec.action === "TRADE" ? "text-emerald-400" : "text-rose-400"} />
                <Stat label={t("lbl.direction")} value={dirLabel[dec.direction] ?? dec.direction} valueClass={dirColor[dec.direction]} />
                <Stat label={t("lbl.grade")} value={gradeLabel[dec.grade] ?? dec.grade} valueClass="text-slate-100" />
                <Stat label={t("lbl.confidence")} value={fmtPct(dec.confidence)} valueClass="text-sky-300" />
              </div>
              <div>
                <div className="mb-2 text-xs uppercase text-slate-500">{t("lbl.validations")}</div>
                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(dec.validations).map(([k, v]) => (
                    <Badge key={k} className={`border-[var(--border)] bg-[var(--panel-2)] ${validationColor[v] ?? "text-slate-400"}`}>
                      {validationLabel[k] ?? "—"}: {validationStatusLabel[v] ?? "—"}
                    </Badge>
                  ))}
                </div>
              </div>
              {dec.reasons.length > 0 && (
                <div>
                  <div className="mb-1 text-xs uppercase text-slate-500">{t("lbl.reasons")}</div>
                  <ul className="list-disc space-y-0.5 pl-5 text-sm text-slate-300">
                    {dec.reasons.map((r) => (
                      <li key={r}>{humanizeReason(r)}</li>
                    ))}
                  </ul>
                </div>
              )}
              {dec.partial && (
                <p className="text-xs text-slate-500">
                  {t("generic.partial_decision")}
                </p>
              )}
            </div>
          ) : (
            <p className="text-sm text-slate-500">Decision unavailable (provider throttled or no bars).</p>
          )}
        </Panel>

        <Panel title={t("stock.consensus")} sub={t("stock.consensus_sub")}>
          {decision?.consensus ? (
            <div className="space-y-3">
              <div className="grid grid-cols-2 gap-2 text-sm">
                <KV k="Grade" v={<Badge className={gradeColor[decision.consensus.grade]}>{gradeLabel[decision.consensus.grade] ?? decision.consensus.grade}</Badge>} />
                <KV k="Direction" v={<span className={dirColor[decision.consensus.direction]}>{dirLabel[decision.consensus.direction] ?? decision.consensus.direction}</span>} />
                <KV k="Confidence" v={fmtPct(decision.consensus.confidence)} />
                <KV k="Agree" v={`${decision.consensus.agree}/${decision.consensus.n_votes}`} />
              </div>
            </div>
          ) : (
            err ? <Unavailable /> : <Spinner />
          )}
        </Panel>
      </div>

      {/* Composite Signal: Trend + AI + Fibonacci */}
      {decision?.signal && (
        <Panel
          title="Composite Signal"
          sub={`Trend ${decision.signal.weights.trend}% + AI ${decision.signal.weights.ai}% + Fibonacci ${decision.signal.weights.fib}%`}
          right={
            <span className={`font-mono text-2xl font-bold tabular-nums ${
              decision.signal.composite >= 75 ? "text-emerald-400" : decision.signal.composite >= 50 ? "text-amber-400" : "text-rose-400"
            }`}>
              {decision.signal.composite.toFixed(0)}
            </span>
          }
        >
          <div className="grid gap-4 sm:grid-cols-3">
            {[
              { label: "Trend", score: decision.signal.trend_score, weight: decision.signal.weights.trend },
              { label: "AI Forecast", score: decision.signal.ai_score, weight: decision.signal.weights.ai },
              { label: "Fibonacci", score: decision.signal.fib_score, weight: decision.signal.weights.fib },
            ].map((s) => (
              <div key={s.label} className="rounded-lg border border-outline-variant/40 bg-surface/40 p-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs uppercase tracking-wide text-slate-500">{s.label}</span>
                  <span className="font-mono text-xs text-slate-400">{s.weight}%</span>
                </div>
                <div className="mt-2 flex items-center gap-2">
                  <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-700">
                    <div
                      className={`h-full ${s.score >= 75 ? "bg-emerald-500" : s.score >= 50 ? "bg-amber-500" : "bg-rose-500"}`}
                      style={{ width: `${s.score}%` }}
                    />
                  </div>
                  <span className="font-mono text-lg font-bold tabular-nums text-slate-100">{s.score.toFixed(0)}</span>
                </div>
              </div>
            ))}
          </div>
        </Panel>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title={t("stock.predictions")} sub={t("stock.predictions_sub")} className="lg:col-span-2">
          {decision?.predictions ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="text-xs uppercase text-slate-500">
                  <tr className="text-left">
                    <th className="py-2 pr-3">Model</th>
                    <th className="py-2 pr-3">Direction</th>
                    <th className="py-2 pr-3">Confidence</th>
                    <th className="py-2 pr-3">Exp. Return</th>
                    <th className="py-2 pr-3">Exp. Risk</th>
                  </tr>
                </thead>
                <tbody>
                  {decision.predictions.map((p) => (
                    <tr key={p.model} className="border-t border-[var(--border)]">
                      <td className="py-2 pr-3 font-medium text-slate-200">{modelLabel[p.model] ?? p.model}</td>
                      <td className={`py-2 pr-3 ${dirColor[p.direction]}`}>{dirLabel[p.direction] ?? p.direction}</td>
                      <td className="py-2 pr-3 tabular-nums">{fmtPct(p.confidence)}</td>
                      <td className="py-2 pr-3 tabular-nums text-emerald-400">{fmt(p.expected_return * 100, 2)}%</td>
                      <td className="py-2 pr-3 tabular-nums text-rose-400">{fmt(p.expected_risk * 100, 2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            err ? <Unavailable /> : <Spinner />
          )}
        </Panel>

        <Panel title={t("stock.regime")} sub="RSI · ADX · EMA · MACD · ATR">
          {features ? (
            <div className="grid grid-cols-2 gap-2 text-sm">
              <KV k="Structure" v={structureLabel[features.market_structure ?? ""] ?? features.market_structure ?? "—"} />
              <KV k="Trend" v={<span className={features.bullish ? "text-emerald-400" : features.bearish ? "text-rose-400" : "text-slate-400"}>{features.bullish ? "Bullish" : features.bearish ? "Bearish" : "Neutral"}</span>} />
              <KV k="RSI" v={fmt(features.rsi)} />
              <KV k="ADX" v={fmt(features.adx)} />
              <KV k="EMA20/50/200" v={`${fmt(features.ema20, 0)} / ${fmt(features.ema50, 0)} / ${fmt(features.ema200, 0)}`} />
              <KV k="ATR" v={fmt(features.atr)} />
              <KV k="+DI / -DI" v={`${fmt(features.plus_di)} / ${fmt(features.minus_di)}`} />
              <KV k="MACD hist" v={fmt(features.macd_hist)} />
              <KV k="Support" v={fmtIDR(features.support)} />
              <KV k="Resistance" v={fmtIDR(features.resistance)} />
            </div>
          ) : (
            err ? <Unavailable /> : <Spinner />
          )}
        </Panel>
      </div>

      {/* Fibonacci setup (PRD §12A) */}
      <Panel
        title={t("stock.fibonacci")}
        sub="38.2% - 61.8% retracement + 127.2% - 261.8% extension"
        right={
          fib ? (
            <Badge
              className={
                fib.rating === "very_strong"
                  ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-400"
                  : fib.rating === "strong"
                  ? "border-sky-500/40 bg-sky-500/10 text-sky-400"
                  : fib.rating === "moderate"
                  ? "border-amber-500/40 bg-amber-500/10 text-amber-400"
                  : "border-rose-500/40 bg-rose-500/10 text-rose-400"
              }
            >
              {ratingLabel[fib.rating] ?? fib.rating} · {fib.score.toFixed(0)}
            </Badge>
          ) : undefined
        }
      >
        {fib ? (
          <div className="grid gap-4 lg:grid-cols-3">
            <div className="grid grid-cols-2 gap-2 text-sm">
              <KV k="Direction" v={<span className="text-emerald-400">{fib.direction === "LONG" ? "Long" : fib.direction}</span>} />
              <KV k="In Buy Zone" v={fib.in_zone ? <span className="text-emerald-400">Yes</span> : <span className="text-rose-400">No</span>} />
              <KV k="Swing High" v={fmtIDR(fib.swing_high)} />
              <KV k="Swing Low" v={fmtIDR(fib.swing_low)} />
              <KV k="Zone" v={fib.zone_ratio != null ? `${(fib.zone_ratio * 100).toFixed(1)}%` : "—"} />
              <KV k="Zone Price" v={fmtIDR(fib.zone_price)} />
              <KV k="Volume" v={volumeStateLabel[fib.volume_state] ?? "—"} />
              <KV k="AI Confirmed" v={fib.ai_confirmed ? "Yes" : "No"} />
            </div>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <KV k="Entry" v={fmtIDR(fib.entry)} />
              <KV k="Stop Loss" v={<span className="text-rose-400">{fmtIDR(fib.stop_loss)}</span>} />
              <KV k="TP1 (127.2%)" v={<span className="text-emerald-400">{fmtIDR(fib.take_profit1)}</span>} />
              <KV k="TP2 (161.8%)" v={<span className="text-emerald-400">{fmtIDR(fib.take_profit2)}</span>} />
              <KV k="TP3 (261.8%)" v={<span className="text-emerald-400">{fmtIDR(fib.take_profit3)}</span>} />
              <KV k="Risk : Reward" v={`1 : ${fmt(fib.risk_reward)}`} />
            </div>
            <div className="flex flex-col gap-1.5">
              <div className="text-[11px] uppercase tracking-wide text-slate-500">Confidence components</div>
              {Object.entries(fib.components).map(([k, v]) => {
                const max = { trend_alignment: 25, volume_confirmation: 25, market_structure: 20, sector_strength: 15, market_breadth: 10, ai_forecast: 10 }[k] ?? 10;
                return (
                  <div key={k} className="flex items-center gap-2">
                    <span className="w-36 truncate text-xs text-slate-400">{fibComponentLabel[k] ?? humanize(k)}</span>
                    <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-700">
                      <div className="h-full bg-sky-500" style={{ width: `${(v / max) * 100}%` }} />
                    </div>
                    <span className="w-8 text-right text-xs tabular-nums text-slate-300">{v.toFixed(0)}</span>
                  </div>
                );
              })}
            </div>
          </div>
        ) : (
          err ? <Unavailable /> : <Spinner />
        )}
      </Panel>
    </div>
  );
}

function Unavailable() {
  return <p className="text-sm text-slate-500">Unavailable — provider throttled or no data.</p>;
}

function KV({ k, v }: { k: string; v: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-2 rounded bg-[var(--panel-2)] px-3 py-1.5">
      <span className="text-xs text-slate-500">{k}</span>
      <span className="font-medium tabular-nums text-slate-100">{v}</span>
    </div>
  );
}
