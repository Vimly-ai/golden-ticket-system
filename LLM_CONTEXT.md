# GOLDEN TICKET SYSTEM: LLM CONTEXT

This document explains the core logic of the Golden Ticket System for any AI agent tasked with optimizing or porting the strategy.

## 1. Core Philosophy
The system combines **Chaos Theory** (Market Structure) with **Machine Learning** (Pattern Recognition) using a **Multi-Timeframe (MTF)** approach.
*   **Chaos Theory (Weekly):** Tells us **WHERE** price will reverse (Feigenbaum Zones).
*   **Machine Learning (15m):** Tells us **IF** price will reverse (KNN Prediction).
*   **Execution (5m):** Tells us **WHEN** to enter (Sniper Entry).

## 2. The Math: Feigenbaum Zones
We use the Feigenbaum Constant ($\delta \approx 4.6692$) to calculate fractal expansion zones.

**Formula:**
1.  `Weekly Range = Previous Week High - Previous Week Low`
2.  `Median = (High + Low) / 2`
3.  `Reversal Zone = Median ± (Weekly Range / √4.6692)`

**Why:**
Markets are non-linear dynamic systems. The Feigenbaum constant governs the bifurcation points (reversals) in chaotic systems.

## 3. The Brain: KNN + Lorentzian Distance
We use a **K-Nearest Neighbors (KNN)** algorithm to predict direction.
*   **Features:** RSI (14), CCI (20), ADX (14), ATR (14).
*   **Distance Metric:** Lorentzian Distance (better for financial time-series than Euclidean).
*   **Logic:** Find the 5 most similar past candles. If the majority were bullish, the bias is Bullish.
*   **MTF Logic:** The ML Bias is calculated on the **15-Minute Timeframe** to filter out noise, even when trading on the 5-Minute chart.

## 4. Advanced Upgrades (From "151 Trading Strategies")
We have integrated three advanced concepts from the paper "151 Trading Strategies" by Kakushadze & Serur:

### A. Elastic Rejection (Mean Reversion)
*   **Logic:** Only take a Chaos Zone reversal if price is also **> 2.0 Standard Deviations** from the 20-period VWAP/SMA (Bollinger Bands).
*   **Why:** Prevents "catching a falling knife." Ensures price is statistically overextended.

### B. Volatility Regime (Adaptive ML)
*   **Logic:**
    *   If `ATR(14) > SMA(ATR, 50)` (High Volatility) -> Use **Shorter Lookback** (500 bars).
    *   If `ATR(14) < SMA(ATR, 50)` (Low Volatility) -> Use **Longer Lookback** (2000 bars).
*   **Why:** Adapts the AI's memory to the current speed of the market.

### C. Chandelier Exit (Profit Taking)
*   **Logic:** Trail stop loss at `Highest High - (3 * ATR)`.
*   **Why:** Allows "Sniper Entries" to turn into "Home Run" swing trades by letting winners run until the trend breaks.

## 5. Risk Management
*   **High Performance Mode:** 3% Risk per trade. Aggressive entry (Touch).
*   **Conservative Mode:** 2% Risk per trade. Rejection entry (Candle Close).
*   **Dynamic Risk:** If ML Confidence is High (ADX > 25), increase risk by 20%.

## 6. Implementation Notes
*   **Entry Timeframe:** 5 Minutes (Sniper Entry).
*   **Trend Timeframe:** 15 Minutes (ML Bias).
*   **Structure Timeframe:** Weekly (Chaos Zones).
*   **Assets:** Gold (XAUUSD), US30, SPX500.
*   **Execution:** Always use Limit Orders at the Zone boundary.
