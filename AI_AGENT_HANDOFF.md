# AI AGENT HANDOFF PROTOCOL: GOLDEN TICKET SYSTEM

**Target Audience:** Autonomous AI Developer Agent (Manus, Cursor, Windsurf, etc.)
**Objective:** Finalize infrastructure for the "Golden Ticket" High-Frequency Trading System.
**Repository:** `https://github.com/Vimly-ai/golden-ticket-system`

---

## 1. SYSTEM CONTEXT (DO NOT HALLUCINATE)
This is a **Multi-Timeframe Confluence System** combining Chaos Theory and Machine Learning.
*   **Weekly Timeframe:** Calculates **Feigenbaum Zones** (Support/Resistance) using $\delta \approx 4.6692$.
*   **15-Minute Timeframe:** Calculates **KNN ML Bias** (Trend Direction) using RSI, CCI, ADX, ATR features.
*   **5-Minute Timeframe:** Executes trades when Price touches a Zone AND ML confirms direction AND Price is "Elastic" (>2.0 StdDev from VWAP).

**Current State:**
*   Logic is **DONE** (Python & Pine Script).
*   Backtesting is **DONE** (Logic verified, but limited by free data).
*   Infrastructure is **PENDING** (Needs Premium Data + Broker Connection).

---

## 2. REPOSITORY MAP
*   `strategies/golden_ticket_final_non_repaint.pine`: **MASTER STRATEGY**. The source of truth for logic.
*   `backtesting/universal_backtest.py`: The Python engine. Needs to be connected to live data.
*   `GOLDEN_TICKET_BLUEPRINT.md`: The architectural roadmap.
*   `151_STRATEGIES_ANALYSIS.md`: The research backing the "Hedge Fund" upgrades.

---

## 3. MISSION CHECKLIST (YOUR TASKS)

### TASK A: Connect Premium Data (Polygon.io)
**Context:** The system needs 2 years of 5-minute data to train the ML model properly. Yahoo Finance (free) only gives 60 days.
**Action:**
1.  Install `polygon-api-client`.
2.  Modify `universal_backtest.py` to replace `yfinance` with `polygon`.
3.  Fetch 2 years of 5m Aggregates for `XAUUSD` (Gold) and `I:DJI` (Dow Jones).

### TASK B: Connect Broker (Interactive Brokers)
**Context:** We need to execute trades automatically.
**Action:**
1.  Install `ib_insync` (Best Python wrapper for IBKR).
2.  Create a new file `live_trading/ibkr_execution.py`.
3.  Implement a class that:
    *   Connects to TWS/Gateway (Port 7497/4001).
    *   Subscribes to Real-time Bars (5s or 5m).
    *   Calculates Indicators on the fly.
    *   Places **Bracket Orders** (Limit Entry + Stop Loss + Take Profit) based on the Strategy Logic.

### TASK C: Deploy to Cloud (VPS)
**Context:** The script must run 24/7.
**Action:**
1.  Set up a `Dockerfile` to containerize the Python environment.
2.  Create a `docker-compose.yml` to run the Strategy + IB Gateway.
3.  Write a `deploy.sh` script for AWS Lightsail or DigitalOcean.

---

## 4. EXECUTION PROMPTS (COPY & PASTE TO AI)

**Prompt 1: Implement Polygon Data**
> "I need you to update the `universal_backtest.py` script in this repo. Replace the `yfinance` data loader with `polygon-api-client`. Create a new method `fetch_polygon_data(ticker, start, end)` that downloads 2 years of 5-minute bars. Ensure it handles pagination automatically. Here is my Polygon API Key: [INSERT_KEY]."

**Prompt 2: Build IBKR Bridge**
> "Create a new script `live_trading/ibkr_execution.py` using the `ib_insync` library. It needs to connect to a local TWS instance. Implement the `GoldenTicketStrategy` logic inside the `onBarUpdate` event. It must calculate the Feigenbaum Zones from Weekly data and the KNN Bias from 15m data, then execute Limit Orders on the 5m chart. Use the logic exactly as defined in `strategies/golden_ticket_final_non_repaint.pine`."

**Prompt 3: Dockerize for Deployment**
> "Create a `Dockerfile` for this project. It needs Python 3.10, `ib_insync`, `scikit-learn`, `pandas`, and `numpy`. Also create a `docker-compose.yml` that spins up this container alongside an `ib-gateway` container (use a standard image like `ghcr.io/gnzlabs/ib-gateway`)."

---

## 5. SUCCESS METRICS
*   **Data:** Backtest runs on >50,000 bars of 5m data.
*   **Execution:** System places a test trade on IBKR Paper Account.
*   **Latency:** Calculation to Order Submission < 200ms.
