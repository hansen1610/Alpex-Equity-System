// Human-friendly labels for technical tokens (English-friendly). No snake_case reaches the user.

export const engineLabel: Record<string, string> = {
  market_intelligence: "Market Intelligence",
  scanner: "Scanner",
  features: "Features",
  ranking: "Ranking",
  prediction: "Prediction",
  consensus: "Consensus",
  decision: "Decision",
  risk: "Risk",
  sizing: "Position Sizing",
  execution: "Execution",
  fibonacci: "Fibonacci",
  nlp_news: "News & Sentiment",
  portfolio: "Portfolio",
  evaluation: "Evaluation",
};

export const modelLabel: Record<string, string> = {
  xgboost: "XGBoost",
  lightgbm: "LightGBM",
  random_forest: "Random Forest",
  lstm: "LSTM",
  transformer: "Transformer",
};

export const humanize = (s: string | null | undefined): string => {
  if (!s) return "—";
  return s.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
};

export const gradeLabel: Record<string, string> = {
  NO_TRADE: "No Trade",
  WATCHLIST: "Watchlist",
  CANDIDATE: "Candidate",
};

export const dirLabel: Record<string, string> = {
  BUY: "Buy",
  SELL: "Sell",
  HOLD: "Hold",
  NO_TRADE: "No Trade",
};

export const actionLabel: Record<string, string> = {
  TRADE: "Trade",
  NO_TRADE: "No Trade",
};

export const trendLabel: Record<string, string> = {
  bullish: "Bullish",
  bearish: "Bearish",
  neutral: "Neutral",
};

export const structureLabel: Record<string, string> = {
  HH_HL: "Uptrend (HH/HL)",
  LH_LL: "Downtrend (LH/LL)",
  mixed: "Mixed",
  neutral: "Neutral",
};

export const validationLabel: Record<string, string> = {
  trend: "Trend",
  volume: "Volume",
  liquidity: "Liquidity",
  market_breadth: "Market Breadth",
  sector: "Sector",
  risk: "Risk",
  ai: "AI",
};

export const validationStatusLabel: Record<string, string> = {
  pass: "Passed",
  fail: "Failed",
  pending: "Pending",
};

export const fibComponentLabel: Record<string, string> = {
  trend_alignment: "Trend Alignment",
  volume_confirmation: "Volume Confirmation",
  market_structure: "Market Structure",
  sector_strength: "Sector Strength",
  market_breadth: "Market Breadth",
  ai_forecast: "AI Forecast",
};

export const volumeStateLabel: Record<string, string> = {
  spike: "Volume Spike",
  above_avg: "Above Average",
  weak: "Weak",
};

export const ratingLabel: Record<string, string> = {
  very_strong: "Very Strong",
  strong: "Strong",
  moderate: "Moderate",
  ignore: "Ignore",
};

export const engineStatusLabel = (s: string): string =>
  s === "ok" ? "Active" : s === "stub" ? "Pending" : s.charAt(0).toUpperCase() + s.slice(1);

export const yesNo = (b: boolean): string => (b ? "Yes" : "No");

// Humanize a backend reason string into a clean sentence.
export function humanizeReason(r: string): string {
  let s = r;
  // trend not aligned (bearish) with BUY
  s = s.replace(
    /trend not aligned \((\w+)\) with (\w+)/,
    (_, trend, dir) => `Trend not aligned (${trendLabel[trend] ?? trend}) with the ${dirLabel[dir] ?? dir} recommendation`,
  );
  // consensus NO_TRADE/BUY
  s = s.replace(/consensus (\w+)\/(\w+)/, (_, g, d) => `Consensus is ${gradeLabel[g] ?? g} (${dirLabel[d] ?? d})`);
  // governance cap CANDIDATE->WATCHLIST (tier 3)
  s = s.replace(
    /governance cap (\w+)->(\w+) \(tier (\d+)\)/,
    (_, a, b, tier) => `Tier-${tier} data: ${gradeLabel[a] ?? a} downgraded to ${gradeLabel[b] ?? b}`,
  );
  // market_breadth validation failed  /  ... pending (no context)
  s = s.replace(/(\w+) validation failed/, (_, k) => `${validationLabel[k] ?? title(k)} check failed`);
  s = s.replace(/(\w+) pending \(no context\)/, (_, k) => `${validationLabel[k] ?? title(k)} pending — run a scan first`);
  // risk lock (TRADING_LOCK)
  s = s.replace(/risk lock \(TRADING_LOCK\)/, "Risk lock engaged — trading paused");
  // RR 1.0 below minimum 2
  s = s.replace(/RR ([\d.]+) below minimum (\d+)/, "Risk:Reward $1 below the $2 minimum");
  // sizing/other fallbacks: strip remaining underscores + title-case leading word
  s = s.replace(/_/g, " ");
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function title(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
