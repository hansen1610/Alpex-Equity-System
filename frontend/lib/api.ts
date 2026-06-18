// Typed client for the Alpex FastAPI backend (Phase 1-3 endpoints).
const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const API = `${BASE}/api/v1`;

export type TrendDir = "bullish" | "bearish" | "neutral";
export type Direction = "BUY" | "SELL" | "HOLD" | "NO_TRADE";
export type Grade = "NO_TRADE" | "WATCHLIST" | "CANDIDATE";
export type Action = "TRADE" | "NO_TRADE";

export interface Ranking {
  symbol: string;
  as_of: string;
  score: number;
  rank: number;
  components: Record<string, number>;
  trend_direction: TrendDir;
  partial: boolean;
}

export interface Prediction {
  model: string;
  direction: Direction;
  confidence: number;
  expected_return: number;
  expected_risk: number;
}

export interface Consensus {
  grade: Grade;
  direction: Direction;
  confidence: number;
  agree: number;
  n_votes: number;
}

export interface Decision {
  action: Action;
  direction: Direction;
  symbol: string;
  grade: Grade;
  confidence: number;
  validations: Record<string, string>;
  reasons: string[];
  partial: boolean;
}

export interface DecisionBundle {
  symbol: string;
  decision: Decision;
  consensus: Consensus;
  predictions: Prediction[];
}

export interface FeatureVector {
  symbol: string;
  as_of: string;
  close: number;
  ema20: number | null;
  ema50: number | null;
  ema200: number | null;
  rsi: number | null;
  macd: number | null;
  macd_signal: number | null;
  macd_hist: number | null;
  vwap: number | null;
  atr: number | null;
  adx: number | null;
  plus_di: number | null;
  minus_di: number | null;
  trend_strength: number | null;
  support: number | null;
  resistance: number | null;
  market_structure: string | null;
  bullish: boolean;
  bearish: boolean;
  data_tier: number;
}

export interface EngineHealth {
  status: string;
  detail: string;
}

export interface Evaluation {
  win_rate: number;
  profit_factor: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  average_rr: number;
  max_drawdown: number;
  expectancy: number;
  n_trades: number;
  meets_targets?: boolean;
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body?.detail?.reason ?? body?.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });
  if (!res.ok) {
    const b = await res.json().catch(() => ({}));
    throw new Error(b?.detail?.reason ?? b?.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  healthReady: () => get<{ ready: boolean; checks: Record<string, string> }>("/health/ready"),
  engines: () => get<{ engines: Record<string, EngineHealth> }>("/engines"),
  rankings: (limit = 20) => get<Ranking[]>(`/rankings?limit=${limit}`),
  decision: (symbol: string) => get<DecisionBundle>(`/decision/${symbol}`),
  features: (symbol: string) => get<FeatureVector>(`/features/${symbol}`),
  evaluate: (trades: { pnl_fraction: number; rr?: number }[]) =>
    post<Evaluation>("/evaluation", { trades }),
  scan: (index = "LQ45") => post<Ranking[]>(`/rankings/scan?index=${index}&period=1y`),
  train: (limit = 10) => post<unknown>(`/predict/train?index=LQ45&limit=${limit}&period=2y`),
};
