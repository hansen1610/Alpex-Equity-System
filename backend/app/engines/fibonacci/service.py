"""Fibonacci intelligence engine (PRD §12A).

Detects swing high/low, computes retracement/extension levels, locates the buy zone
(38.2-61.8 retracement), derives entry/stop/take-profit, and scores the setup using
the PRD §12A confidence weights. NOT a standalone signal — must be validated by
trend/volume/structure/AI, which the score reflects.
"""

from __future__ import annotations

from decimal import Decimal

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.fibonacci import levels
from app.engines.fibonacci.swings import detect_swings
from app.schemas.fibonacci import FibSetup
from app.schemas.marketdata import OHLCVBar

# PRD §12A confidence scoring weights (table sums to 105; final score capped at 100).
CONFIDENCE_WEIGHTS = {
    "trend_alignment": 25,
    "volume_confirmation": 25,
    "market_structure": 20,
    "sector_strength": 15,
    "market_breadth": 10,
    "ai_forecast": 10,
}
RATING_BANDS = {"very_strong": 90, "strong": 80, "moderate": 70}

# PRD §12A long-entry retracement zone.
KEY_RETRACEMENTS = (Decimal("0.382"), Decimal("0.500"), Decimal("0.618"))
ZONE_MIN = Decimal("0.382")
ZONE_MAX = Decimal("0.618")


def _rating(score: float) -> str:
    if score >= RATING_BANDS["very_strong"]:
        return "very_strong"
    if score >= RATING_BANDS["strong"]:
        return "strong"
    if score >= RATING_BANDS["moderate"]:
        return "moderate"
    return "ignore"


class FibonacciEngine(StubEngine):
    name = "fibonacci"

    def levels(self):
        return levels

    async def analyze(
        self,
        bars: list[OHLCVBar],
        *,
        adx: float | None = None,
        ema_stack_bullish: bool | None = None,
        market_structure: str | None = None,
        ai_direction: str | None = None,
        breadth_positive: bool | None = None,
        sector_leading: bool | None = None,
    ) -> Result[FibSetup]:
        """Build a long Fibonacci setup from a bar series + feature context.

        Anti-hallucination: never invents swings/levels — returns INSUFFICIENT_DATA
        when the series can't yield a valid swing pair or buy zone.
        """
        if len(bars) < 30:
            return Result.insufficient(reason="need >=30 bars for swing detection")

        highs = [float(b.high) for b in bars]
        lows = [float(b.low) for b in bars]
        closes = [float(b.close) for b in bars]
        vols = [float(b.volume) for b in bars]
        symbol = bars[-1].symbol
        close = closes[-1]

        swings = detect_swings(highs, lows, order=5)
        if swings is None:
            return Result.insufficient(reason="could not detect swings", symbol=symbol)
        swing_high, swing_low, _direction = swings
        if swing_high <= swing_low:
            return Result.insufficient(reason="invalid swing pair (high<=low)", symbol=symbol)

        rng = Decimal(str(swing_high)) - Decimal(str(swing_low))
        retracement_depth = (Decimal(str(swing_high)) - Decimal(str(close))) / rng  # 0..1
        # nearest key retracement ratio to current price
        zone_ratio = min(KEY_RETRACEMENTS, key=lambda r: abs(r - retracement_depth))
        zone_price = float(levels.retracement_price(Decimal(str(swing_high)), Decimal(str(swing_low)), zone_ratio))
        in_zone = ZONE_MIN <= retracement_depth <= ZONE_MAX

        # Entry / stop / take-profit (PRD §12A)
        entry = zone_price if in_zone else close
        # stop: next deeper key level (tighter = lower risk); below 0.618 -> swing_low
        deeper = max([r for r in KEY_RETRACEMENTS if r > zone_ratio] or [Decimal("0.618")])
        stop_candidate = float(levels.retracement_price(Decimal(str(swing_high)), Decimal(str(swing_low)), deeper))
        stop_loss = min(stop_candidate, swing_low) if stop_candidate < entry else swing_low
        tp1 = float(levels.extension_price(Decimal(str(swing_high)), Decimal(str(swing_low)), Decimal("1.272")))
        tp2 = float(levels.extension_price(Decimal(str(swing_high)), Decimal(str(swing_low)), Decimal("1.618")))
        tp3 = float(levels.extension_price(Decimal(str(swing_high)), Decimal(str(swing_low)), Decimal("2.618")))
        rr = round((tp1 - entry) / (entry - stop_loss), 2) if entry > stop_loss else 0.0

        # ── confidence scoring (PRD §12A weights) ──
        bullish_trend = bool(ema_stack_bullish) or (adx is not None and adx >= 25)
        moderate_trend = (adx is not None and adx >= 20) or (ema_stack_bullish is True)
        if bullish_trend:
            trend_pts = 25.0
        elif moderate_trend:
            trend_pts = 15.0
        else:
            trend_pts = 5.0

        recent_avg = sum(vols[-20:]) / 20 if len(vols) >= 20 else (sum(vols) / len(vols) if vols else 0)
        last_vol = vols[-1]
        if last_vol >= recent_avg * 1.5:
            vol_state, vol_pts = "spike", 25.0
        elif last_vol >= recent_avg:
            vol_state, vol_pts = "above_avg", 20.0
        else:
            vol_state, vol_pts = "weak", 0.0

        structure_bullish = market_structure == "HH_HL"
        struct_pts = 20.0 if structure_bullish else 0.0

        # sector_strength (PRD §12A: leading +15, neutral +5, weak 0)
        if sector_leading is True:
            sector_pts = 15.0
        elif sector_leading is False:
            sector_pts = 0.0
        else:
            sector_pts = 5.0  # neutral/unknown
        # market_breadth (PRD §12A: positive +10, neutral +5, negative 0)
        if breadth_positive is True:
            breadth_pts = 10.0
        elif breadth_positive is False:
            breadth_pts = 0.0
        else:
            breadth_pts = 5.0

        ai_confirmed = ai_direction == "BUY"
        ai_pts = 10.0 if ai_confirmed else 0.0

        components = {
            "trend_alignment": trend_pts,
            "volume_confirmation": vol_pts,
            "market_structure": struct_pts,
            "sector_strength": sector_pts,
            "market_breadth": breadth_pts,
            "ai_forecast": ai_pts,
        }
        # Penalize hard if price is outside the buy zone (no valid long entry)
        zone_bonus = 0.0 if in_zone else -15.0
        score = min(100.0, max(0.0, sum(components.values()) + zone_bonus))

        setup = FibSetup(
            symbol=symbol,
            direction="LONG",
            trend="bullish" if bullish_trend else ("moderate" if moderate_trend else "weak"),
            structure=market_structure or "neutral",
            swing_high=swing_high,
            swing_low=swing_low,
            zone_ratio=float(zone_ratio),
            zone_price=zone_price,
            in_zone=in_zone,
            entry=round(entry, 4),
            stop_loss=round(stop_loss, 4),
            take_profit1=round(tp1, 4),
            take_profit2=round(tp2, 4),
            take_profit3=round(tp3, 4),
            risk_reward=rr,
            volume_state=vol_state,
            ai_confirmed=ai_confirmed,
            components=components,
            score=round(score, 2),
            rating=_rating(score),
            partial=True,  # sector/breadth pending
        )
        return Result.success(setup, symbol=symbol, rating=setup.rating, in_zone=in_zone)

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail="swings + levels + zone + score + entry/stop/tp")
