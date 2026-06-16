# PRD.md

# Indonesian Equity AI Trading Platform

## Product Requirements Document (PRD)

Version: 1.0

---

# 1. EXECUTIVE SUMMARY

## Project Name

Indonesian Equity AI Trading Platform

## Purpose

Membangun sistem AI Trading Assistant untuk pasar saham Indonesia yang mampu melakukan:

* Market Scanning
* Stock Ranking
* Trade Recommendation
* Position Sizing
* Risk Assessment
* Auto Buy
* Auto Sell
* Auto Take Profit
* Auto Stop Loss
* Portfolio Monitoring
* Performance Evaluation

Sistem difokuskan pada perdagangan saham Indonesia yang terdaftar di Bursa Efek Indonesia (BEI).

---

# 2. PRODUCT VISION

Membangun platform trading saham Indonesia yang mampu:

1. Memindai saham likuid secara otomatis.
2. Mengidentifikasi peluang terbaik.
3. Menghitung probabilitas keberhasilan.
4. Menentukan ukuran posisi.
5. Melakukan eksekusi otomatis.
6. Mengelola risiko secara ketat.
7. Menghasilkan laporan transparan.
8. Belajar dari performa historis.

---

# 3. CORE PRINCIPLES

## Principle 1

Capital Preservation First

Perlindungan modal lebih penting daripada mencari keuntungan.

## Principle 2

Risk Before Return

Risiko selalu dievaluasi sebelum entry.

## Principle 3

No Trade Is A Valid Decision

Tidak trading adalah keputusan yang valid.

## Principle 4

Explainable Decisions

Semua keputusan harus dapat dijelaskan.

## Principle 5

Data Integrity

Tidak boleh ada data yang diada-adakan.

---

# 4. MARKET SCOPE

## Included

Saham Indonesia

Universe:

* LQ45
* IDX80
* Kompas100

Optional:

* Top 200 Most Liquid Stocks

---

## Excluded

* Cryptocurrency
* Forex
* Futures
* Options
* Derivatives
* Illiquid Stocks
* Suspended Stocks

---

# 5. TARGET TRADING STYLE

## Primary

Intraday Momentum Trading

Holding:

Menit hingga beberapa jam

---

## Secondary

Swing Trading

Holding:

2 hingga 10 hari

---

# 6. DATA SOURCES

## Tier 1 (Official Sources)

Highest Priority

* Bursa Efek Indonesia
* Laporan Keuangan Emiten
* Corporate Actions

Used For:

* Fundamental Data
* Financial Reports
* Earnings
* Corporate Actions

---

## Tier 2 (Market Data)

* Yahoo Finance
* Google Finance
* Broker Market Feed

Used For:

* Historical Prices
* Volume
* Backtesting

---

## Tier 3 (Research Sources)

* Kaggle Datasets

Used For:

* Research
* Backtesting
* Model Training

Not Production Data

---

## Tier 4 (Market Intelligence)

* TradingView
* Stockbit
* RTI Business
* IDN Financials
* Kontan

Used For:

* Sentiment Analysis
* Market Context
* Sector Analysis
* Validation

---

# 7. DATA GOVERNANCE

Priority Order:

Tier 1 > Tier 2 > Tier 3 > Tier 4

If conflict occurs:

Use higher priority source.

If conflict unresolved:

Return:

DATA_CONFLICT

Do Not Trade

---

# 8. ANTI-HALLUCINATION POLICY

The system must never:

* Invent prices
* Invent volume
* Invent indicators
* Invent earnings
* Invent financial statements
* Invent broker activity
* Invent foreign flow
* Invent predictions

Allowed Responses:

NO_TRADE

WAIT

INSUFFICIENT_DATA

DATA_CONFLICT

---

# 9. MARKET INTELLIGENCE ENGINE

Before evaluating stocks analyze:

## Index Analysis

* IHSG Trend
* LQ45 Trend
* IDX80 Trend

---

## Market Breadth

* Advance Decline Ratio
* Sector Breadth
* Volume Breadth

---

## Sector Rotation

Monitor:

* Banking
* Energy
* Coal
* Nickel
* Technology
* Consumer
* Healthcare
* Property

---

## Institutional Activity

Analyze:

* Foreign Flow
* Broker Summary
* Institutional Participation

---

# 10. MARKET SCANNER

Every 1 minute:

Scan:

* LQ45
* IDX80
* Kompas100

Collect:

Price

Volume

Liquidity

Trend

Momentum

Volatility

Relative Strength

---

# 11. FEATURE ENGINEERING

Generate:

RSI

MACD

EMA20

EMA50

EMA200

VWAP

ATR

ADX

Volume Profile

Support Resistance

Market Structure

Trend Strength

Fibonacci Retracement

Fibonacci Extension

Breakout Signals

Pullback Signals

---

# 12. STOCK RANKING ENGINE

Calculate:

Trend Score

Momentum Score

Volume Score

Liquidity Score

Relative Strength Score

Sector Score

Market Breadth Score

Risk Score

AI Confidence Score

---

Final Score:

0-100

---

Ranking:

Top 20 Stocks

Every 1 Minute

---

# 13. AI PREDICTION ENGINE

Responsibilities:

Predict:

Direction

Expected Return

Expected Risk

Confidence

---

Models:

XGBoost

LightGBM

Random Forest

LSTM

Transformer

---

Output:

BUY

SELL

HOLD

NO_TRADE

---

# 14. CONSENSUS ENGINE

Single model decisions prohibited.

Minimum:

3 Models Agree

---

Confidence Threshold:

Below 75:

NO_TRADE

75-85:

WATCHLIST

Above 85:

TRADE_CANDIDATE

---

# 15. TRADE DECISION ENGINE

Required Validation:

Trend Validation

Volume Validation

Liquidity Validation

Market Breadth Validation

Sector Validation

Risk Validation

AI Validation

---

All checks must pass.

---

# 16. RISK ENGINE

Highest Priority Module

---

Risk Per Trade:

0.5% - 1%

---

Maximum Daily Loss:

2%

---

Maximum Weekly Loss:

5%

---

Maximum Drawdown:

10%

---

Maximum Portfolio Exposure:

20%

---

If breached:

TRADING_LOCK

---

# 17. POSITION SIZING ENGINE

Inputs:

Capital

Risk Tolerance

Volatility

Portfolio Exposure

---

Outputs:

Position Size

Stop Loss

Take Profit

Risk Reward Ratio

---

Minimum RR:

1:2

Preferred RR:

1:3

---

# 18. EXECUTION ENGINE

Functions:

Auto Buy

Auto Sell

Auto Stop Loss

Auto Take Profit

Trailing Stop

Order Monitoring

Order Validation

Trade Logging

---

# 19. TRADE LIFECYCLE

Market Scan

↓

Ranking

↓

AI Analysis

↓

Risk Validation

↓

Entry

↓

Position Monitoring

↓

Scale In / Scale Out

↓

Take Profit / Stop Loss

↓

Exit

↓

Trade Review

---

# 20. PORTFOLIO MANAGEMENT

Monitor:

Portfolio Value

Cash Balance

Open Positions

Sector Allocation

Drawdown

Exposure

PnL

---

# 21. NLP & NEWS ENGINE

Analyze:

Financial Reports

Corporate Announcements

Economic News

Sector News

Company News

---

Generate:

Bullish Score

Bearish Score

Neutral Score

Confidence Score

---

News cannot override risk controls.

---

# 22. DAILY SELF EVALUATION

After Market Close

Calculate:

Win Rate

Profit Factor

Sharpe Ratio

Sortino Ratio

Average RR

Maximum Drawdown

---

Identify:

Best Trades

Worst Trades

Missed Opportunities

---

Generate Daily Report

---

# 23. DASHBOARD

Display:

Portfolio Value

Cash

PnL

Open Positions

Risk Exposure

Top Ranked Stocks

Market Regime

AI Recommendations

Trade History

System Health

---

# 24. TECHNOLOGY STACK

Backend:

Python

FastAPI

---

Database:

PostgreSQL

TimescaleDB

Redis

---

Machine Learning:

PyTorch

Scikit-Learn

XGBoost

LightGBM

---

Frontend:

Next.js

React

---

Infrastructure:

Docker

Kubernetes

Prometheus

Grafana

---

# 25. DEVELOPMENT PHASES

Phase 1

Market Data

---

Phase 2

Scanner

Ranking

Rule Engine

---

Phase 3

Risk Engine

Position Sizing

---

Phase 4

Paper Trading

---

Phase 5

AI Prediction Engine

---

Phase 6

Broker Integration

---

Phase 7

Limited Capital Deployment

---

Phase 8

Production Deployment

---

# 26. SUCCESS CRITERIA

Paper Trading:

Minimum 60 Days

---

Target Metrics

Profit Factor > 1.8

Sharpe Ratio > 1.5

Maximum Drawdown < 10%

Positive Expectancy

Risk Controls Functional

---

No Live Trading Allowed Before Successful Paper Trading Validation.

---

# 12A. FIBONACCI INTELLIGENCE ENGINE

## Objective

The Fibonacci Intelligence Engine is responsible for identifying high-probability entry zones, pullback zones, continuation zones, reversal zones, stop loss zones, and profit targets.

Fibonacci must not be used as a standalone signal.

Fibonacci analysis must always be validated by:

* Trend Structure
* Volume
* Market Breadth
* Sector Strength
* AI Consensus

---

## Supported Fibonacci Levels

### Fibonacci Retracement

23.6%

38.2%

50.0%

61.8%

78.6%

---

### Fibonacci Extension

127.2%

161.8%

261.8%

423.6%

---

## Input Requirements

Required:

Swing High

Swing Low

Trend Direction

Volume Profile

Market Structure

Liquidity Score

Sector Strength

Market Breadth

---

## Market Structure Validation

The engine must identify:

Higher High

Higher Low

Lower High

Lower Low

Break of Structure (BOS)

Change of Character (CHOCH)

Trend Continuation

Trend Reversal

---

## Multi Timeframe Analysis

The engine must calculate Fibonacci levels on:

Daily

4 Hour

1 Hour

15 Minute

5 Minute

---

## Fibonacci Confluence Detection

Detect areas where multiple Fibonacci levels overlap.

Example:

Daily 61.8%

4H 61.8%

1H 50%

If located within the same price zone:

Increase confidence score.

---

## Fibonacci Confidence Scoring

### Trend Alignment

Strong Trend:
+25

Moderate Trend:
+15

Weak Trend:
+5

---

### Volume Confirmation

Volume Above Average:
+20

Volume Spike:
+25

Weak Volume:
0

---

### Market Structure

Bullish Structure:
+20

Bearish Structure:
+20

Neutral:
0

---

### Sector Strength

Leading Sector:
+15

Neutral Sector:
+5

Weak Sector:
0

---

### Market Breadth

Positive Breadth:
+10

Neutral:
+5

Negative:
0

---

### AI Forecast Confirmation

Bullish Forecast:
+10

Bearish Forecast:
+10

No Confirmation:
0

---

## Fibonacci Opportunity Rating

90-100

Very Strong

---

80-89

Strong

---

70-79

Moderate

---

Below 70

Ignore

---

## Entry Rules

Long Position

Requirements:

Trend Bullish

Price Retraces to 38.2%, 50%, or 61.8%

Volume Confirmation Present

AI Confidence Above Threshold

Risk Validation Approved

---

Short Position (if supported)

Requirements:

Trend Bearish

Price Retraces to Resistance Fibonacci Zone

Volume Confirmation Present

AI Confidence Above Threshold

Risk Validation Approved

---

## Stop Loss Logic

Default:

Below next Fibonacci level

OR

Below market structure support

Whichever provides lower risk.

---

## Take Profit Logic

Targets:

TP1 = 127.2%

TP2 = 161.8%

TP3 = 261.8%

Partial exits allowed.

---

## Anti-Hallucination Rules

The system must never:

Invent Fibonacci levels.

Invent swing highs.

Invent swing lows.

Invent support levels.

Invent resistance levels.

Invent volume confirmation.

If required inputs are missing:

Return:

INSUFFICIENT_DATA

---

## Trade Output Example

Stock:

BBCA

Trend:

Bullish

Fibonacci Zone:

61.8%

Volume:

Above Average

Market Structure:

Higher High Higher Low

AI Confidence:

87%

Fibonacci Score:

92

Recommendation:

BUY

Stop Loss:

Calculated Automatically

Take Profit:

127.2% Extension

Risk Reward:

1:3

---

# 12B. FIBONACCI LEARNING ENGINE

## Objective

Evaluate historical performance of Fibonacci-based setups.

---

## Track

Winning Trades

Losing Trades

Average Return

Average Drawdown

Risk Reward

Sector Performance

Market Regime Performance

---

## Optimization

Identify:

Best Fibonacci Levels

Best Timeframes

Best Market Conditions

Best Sectors

Best Risk Settings

---

## Learning Output

Generate weekly reports:

Most profitable Fibonacci setup

Least profitable Fibonacci setup

Recommended parameter adjustments

Suggested risk changes

Model confidence adjustments

---

The Fibonacci Engine must continuously improve based on historical performance and real market outcomes.
