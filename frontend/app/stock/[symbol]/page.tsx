"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api, type DecisionBundle, type FeatureVector } from "../../../lib/api";
import { dirColor, fmt, fmtIDR, fmtPct, gradeColor, validationColor } from "../../../lib/format";
import { Badge, ErrorBanner, Panel, Spinner, Stat } from "../../../components/ui";

export default function StockPage() {
  const params = useParams<{ symbol: string }>();
  const symbol = params.symbol;
  const [bundle, setBundle] = useState<{
    symbol: string;
    decision: DecisionBundle | null;
    features: FeatureVector | null;
    err: string | null;
  }>({ symbol: "", decision: null, features: null, err: null });

  useEffect(() => {
    let alive = true;
    (async () => {
      const [d, f] = await Promise.all([
        api.decision(symbol).catch((e) => ({ error: e })),
        api.features(symbol).catch((e) => ({ error: e })),
      ]);
      if (!alive) return;
      setBundle({
        symbol,
        decision: d && "error" in d ? null : (d as DecisionBundle),
        features: f && "error" in f ? null : (f as FeatureVector),
        err: d && "error" in d ? String((d as { error: unknown }).error) : null,
      });
    })();
    return () => {
      alive = false;
    };
  }, [symbol]);

  if (bundle.symbol !== symbol) return <Spinner label={`Analyzing ${symbol}…`} />;
  const decision = bundle.decision;
  const features = bundle.features;
  const err = bundle.err;
  const dec = decision?.decision;

  return (
    <div className="space-y-6">
      <div className="flex items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold">{symbol}</h1>
          <p className="text-sm text-slate-500">
            Close {features ? fmtIDR(features.close) : "—"} ·{" "}
            {features?.market_structure ?? "—"} · Tier {features?.data_tier ?? "—"} (yfinance = Tier 3, unverified)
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
        <Panel title="AI Decision" sub="PRD §15 — all validations must pass" className="lg:col-span-2">
          {dec ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <Stat label="Action" value={dec.action} valueClass={dec.action === "TRADE" ? "text-emerald-400" : "text-rose-400"} />
                <Stat label="Direction" value={dec.direction} valueClass={dirColor[dec.direction]} />
                <Stat label="Grade" value={dec.grade} valueClass="text-slate-100" />
                <Stat label="Confidence" value={fmtPct(dec.confidence)} valueClass="text-sky-300" />
              </div>
              <div>
                <div className="mb-2 text-xs uppercase text-slate-500">Validations</div>
                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(dec.validations).map(([k, v]) => (
                    <Badge key={k} className={`border-[var(--border)] bg-[var(--panel-2)] ${validationColor[v] ?? "text-slate-400"}`}>
                      {k}: {v}
                    </Badge>
                  ))}
                </div>
              </div>
              {dec.reasons.length > 0 && (
                <div>
                  <div className="mb-1 text-xs uppercase text-slate-500">Reasons</div>
                  <ul className="list-disc space-y-0.5 pl-5 text-sm text-slate-300">
                    {dec.reasons.map((r) => (
                      <li key={r}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
              {dec.partial && (
                <p className="text-xs text-slate-500">
                  Partial decision — some validations are pending (volume/liquidity/breadth/sector) until later phases.
                </p>
              )}
            </div>
          ) : (
            <p className="text-sm text-slate-500">Decision unavailable (provider throttled or no bars).</p>
          )}
        </Panel>

        <Panel title="Consensus" sub="PRD §14 — ≥3 models agree">
          {decision?.consensus ? (
            <div className="space-y-3">
              <div className="grid grid-cols-2 gap-2 text-sm">
                <KV k="Grade" v={<Badge className={gradeColor[decision.consensus.grade]}>{decision.consensus.grade}</Badge>} />
                <KV k="Direction" v={<span className={dirColor[decision.consensus.direction]}>{decision.consensus.direction}</span>} />
                <KV k="Confidence" v={fmtPct(decision.consensus.confidence)} />
                <KV k="Agree" v={`${decision.consensus.agree}/${decision.consensus.n_votes}`} />
              </div>
            </div>
          ) : (
            err ? <Unavailable /> : <Spinner />
          )}
        </Panel>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title="Model Predictions" sub="PRD §13 — per-model vote" className="lg:col-span-2">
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
                      <td className="py-2 pr-3 font-medium text-slate-200">{p.model}</td>
                      <td className={`py-2 pr-3 ${dirColor[p.direction]}`}>{p.direction}</td>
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

        <Panel title="Market Regime" sub="PRD §11 features">
          {features ? (
            <div className="grid grid-cols-2 gap-2 text-sm">
              <KV k="Structure" v={features.market_structure ?? "—"} />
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
