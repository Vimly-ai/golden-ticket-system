# QuantMuse Integration Guide

This guide explains how to integrate the **Golden Ticket Strategy** into the **QuantMuse** framework for automated Python-based trading.

## 1. Prerequisites
*   A working installation of [QuantMuse](https://github.com/0xemmkty/QuantMuse).
*   Python 3.10+.
*   `scikit-learn` and `yfinance` installed.

## 2. Installation
1.  Copy `strategies/golden_ticket_strategy.py` (from this repo) to `QuantMuse/data_service/strategies/`.
2.  Copy `examples/quantmuse_universal_backtest.py` to `QuantMuse/examples/`.

## 3. Configuration
The strategy is pre-configured with the following defaults:
*   **Risk per Trade:** 3% (Dynamic).
*   **ML Lookback:** 500 bars (optimized for 15m/1h data).
*   **KNN Neighbors:** 5.
*   **Timeframe:** 5 Minutes (Entry) + 15 Minutes (ML Trend).

## 4. Running a Backtest
Execute the universal backtest script to verify performance across multiple markets. Ensure you have 5-minute data available.

```bash
python3 examples/quantmuse_universal_backtest.py
```

## 5. Live Trading
To go live, instantiate the `GoldenTicketStrategy` in your QuantMuse live trading script and connect it to your broker adapter (IBKR, Alpaca, etc.).

```python
from data_service.strategies.golden_ticket_strategy import GoldenTicketStrategy
strategy = GoldenTicketStrategy(risk_per_trade=0.03)
engine.run(strategy)
```
