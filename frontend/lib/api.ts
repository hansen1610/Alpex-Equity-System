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

export interface SignalComposite {
  trend_score: number;
  ai_score: number;
  fib_score: number;
  composite: number;
  weights: Record<string, number>;
}

export interface DecisionBundle {
  symbol: string;
  decision: Decision;
  consensus: Consensus;
  predictions: Prediction[];
  signal: SignalComposite | null;
  fib: FibSetup | null;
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

export interface Position {
  symbol: string;
  qty: number;
  avg_price: number;
  last_price: number | null;
  market_value: number | null;
  unrealized_pnl: number | null;
  stop_loss: number | null;
  take_profit: number | null;
}

export interface Portfolio {
  capital: number;
  cash: number;
  portfolio_value: number;
  market_value: number;
  cost_basis: number;
  exposure_pct: number;
  pnl: number;
  pnl_pct: number;
  open_positions: number;
  positions: Position[];
}

export interface TradeRow {
  ts: string;
  symbol: string;
  side: "BUY" | "SELL";
  qty: number;
  price: number;
  notional: number;
  realized_pnl: number;
  reason: string;
  source: string;
}

export interface FibSetup {
  symbol: string;
  direction: string;
  trend: string;
  structure: string;
  swing_high: number;
  swing_low: number;
  zone_ratio: number | null;
  zone_price: number | null;
  in_zone: boolean;
  entry: number;
  stop_loss: number;
  take_profit1: number;
  take_profit2: number;
  take_profit3: number;
  risk_reward: number;
  volume_state: string;
  ai_confirmed: boolean;
  components: Record<string, number>;
  score: number;
  rating: string;
  partial: boolean;
}

export interface SettingField {
  key: string;
  label: string;
  group: string;
  type: "number" | "int" | "bool";
  min: number | null;
  max: number | null;
  value: number | boolean;
}

export interface MarketAssessment {
  breadth: {
    advancers: number;
    decliners: number;
    neutral: number;
    ad_ratio: number;
    bullish_pct: number;
  };
  index_trend: string;
  sector_rotation: { sector: string; n: number; bullish: number; avg_score: number }[];
  foreign_flow: null;
  broker_activity: null;
  institutional: null;
  partial: boolean;
  universe?: number;
}

export interface SentimentResult {
  bullish: number;
  bearish: number;
  neutral: number;
  confidence: number;
  n_items: number;
  status?: string;
  reason?: string;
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

async function put<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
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
  portfolio: () => get<Portfolio>("/portfolio"),
  trades: (limit = 50) => get<TradeRow[]>(`/trades?limit=${limit}`),
  execute: (symbol: string) => post<unknown>(`/execute/${symbol}?period=1y`),
  fib: (symbol: string) => get<FibSetup>(`/fibonacci/${symbol}`),
  getSettings: () => get<{ fields: SettingField[] }>("/settings"),
  saveSettings: (body: Record<string, unknown>) => put<{ fields: SettingField[] }>("/settings", body),
  market: () => get<MarketAssessment>("/market"),
  sentiment: (texts: string[]) => post<SentimentResult>("/sentiment", { texts }),
};
