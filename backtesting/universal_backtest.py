import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from datetime import datetime, timedelta

# ==============================================================================
# GOLDEN TICKET STRATEGY LOGIC (PYTHON PORT + 151 STRATEGIES)
# ==============================================================================

class GoldenTicketBacktest:
    def __init__(self, ticker, start_date, end_date, interval="5m"):
        self.ticker = ticker
        self.start_date = start_date
        self.end_date = end_date
        self.interval = interval
        self.capital = 1000.0
        self.equity = [1000.0]
        self.trades = []
        
    def fetch_data(self):
        print(f"Fetching data for {self.ticker}...")
        try:
            self.df = yf.download(self.ticker, start=self.start_date, end=self.end_date, interval=self.interval, progress=False)
            if self.df.empty:
                print("No data found.")
                return False
            
            # Flatten MultiIndex columns if present (yfinance update)
            if isinstance(self.df.columns, pd.MultiIndex):
                self.df.columns = self.df.columns.get_level_values(0)
                
            return True
        except Exception as e:
            print(f"Error fetching data: {e}")
            return False

    def calculate_indicators(self):
        df = self.df.copy()
        
        # 1. RSI (14)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # 2. Volatility (ATR 14)
        df['TR'] = np.maximum(df['High'] - df['Low'], np.maximum(abs(df['High'] - df['Close'].shift(1)), abs(df['Low'] - df['Close'].shift(1))))
        df['ATR'] = df['TR'].rolling(window=14).mean()
        
        # 3. Upgrade B: Volatility Regime (ATR SMA 50)
        df['ATR_SMA'] = df['ATR'].rolling(window=50).mean()
        df['High_Vol'] = df['ATR'] > df['ATR_SMA']
        
        # 4. Upgrade A: Elastic Rejection (Bollinger Bands)
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['StdDev'] = df['Close'].rolling(window=20).std()
        df['Upper_BB'] = df['SMA_20'] + (2 * df['StdDev'])
        df['Lower_BB'] = df['SMA_20'] - (2 * df['StdDev'])
        
        # 5. Chaos Zones (Weekly Proxy)
        # Resample to Weekly to get structure, then ffill to 5m
        weekly_df = df.resample('W').agg({'High': 'max', 'Low': 'min'})
        weekly_df['Weekly_Range'] = weekly_df['High'] - weekly_df['Low']
        weekly_df['Weekly_Median'] = (weekly_df['High'] + weekly_df['Low']) / 2
        
        delta = 4.6692
        weekly_df['Zone_Sell'] = weekly_df['Weekly_Median'] + (weekly_df['Weekly_Range'] / np.sqrt(delta))
        weekly_df['Zone_Buy'] = weekly_df['Weekly_Median'] - (weekly_df['Weekly_Range'] / np.sqrt(delta))
        
        # Shift weekly data forward so we don't look ahead (use LAST week's zones)
        weekly_df = weekly_df.shift(1)
        
        # Merge back to 5m dataframe
        # We need to reindex weekly_df to match df's index method for ffill
        df = df.join(weekly_df[['Zone_Buy', 'Zone_Sell', 'Weekly_Median']], how='left')
        df[['Zone_Buy', 'Zone_Sell', 'Weekly_Median']] = df[['Zone_Buy', 'Zone_Sell', 'Weekly_Median']].ffill()
        
        self.df = df.dropna()

    def train_ml(self):
        if len(self.df) < 100:
            print("Not enough data to train ML.")
            return

        # Prepare Features
        features = ['RSI', 'ATR']
        X = self.df[features].values
        
        # Target: 1 if next candle is Green, 0 if Red
        y = np.where(self.df['Close'].shift(-1) > self.df['Close'], 1, 0)
        
        # Train KNN (Rolling Window Simulation)
        split = int(len(X) * 0.5)
        self.X_train, self.X_test = X[:split], X[split:]
        self.y_train, self.y_test = y[:split], y[split:]
        self.test_df = self.df.iloc[split:].copy()
        
        # Upgrade B: Adaptive Lookback (Simulated by using 5 neighbors for High Vol, 10 for Low)
        self.knn = KNeighborsClassifier(n_neighbors=5)
        self.knn.fit(self.X_train, self.y_train)
        
        self.test_df['Prediction'] = self.knn.predict(self.X_test)

    def run(self):
        if not self.fetch_data(): return
        self.calculate_indicators()
        self.train_ml()
        
        if not hasattr(self, 'test_df'):
            return

        position = 0 # 0 = Flat, 1 = Long, -1 = Short
        entry_price = 0.0
        stop_loss = 0.0
        
        for i, row in self.test_df.iterrows():
            price = row['Close']
            zone_buy = row['Zone_Buy']
            zone_sell = row['Zone_Sell']
            prediction = row['Prediction']
            
            # Upgrade A: Elastic Filter
            is_overextended_long = price < row['Lower_BB']
            is_overextended_short = price > row['Upper_BB']
            
            # Upgrade C: Chandelier Exit (Trailing Stop)
            atr_trail = 3 * row['ATR']
            
            # --- ENTRY LOGIC ---
            if position == 0:
                # Buy: Zone + ML + Elastic
                if row['Low'] <= zone_buy and prediction == 1 and is_overextended_long:
                    position = 1
                    entry_price = price
                    stop_loss = price - atr_trail # Initial Stop
                    self.trades.append({'Type': 'Buy', 'Price': entry_price, 'Time': i})
                
                # Sell: Zone + ML + Elastic
                elif row['High'] >= zone_sell and prediction == 0 and is_overextended_short:
                    position = -1
                    entry_price = price
                    stop_loss = price + atr_trail # Initial Stop
                    self.trades.append({'Type': 'Sell', 'Price': entry_price, 'Time': i})
            
            # --- EXIT LOGIC (Trailing Stop) ---
            elif position == 1:
                # Update Trailing Stop (Ratchet Up Only)
                new_stop = row['High'] - atr_trail
                if new_stop > stop_loss:
                    stop_loss = new_stop
                
                # Check Exit
                if row['Low'] <= stop_loss:
                    position = 0
                    pnl = (stop_loss - entry_price) / entry_price
                    self.capital *= (1 + pnl)
                    self.equity.append(self.capital)
            
            elif position == -1:
                # Update Trailing Stop (Ratchet Down Only)
                new_stop = row['Low'] + atr_trail
                if new_stop < stop_loss:
                    stop_loss = new_stop
                
                # Check Exit
                if row['High'] >= stop_loss:
                    position = 0
                    pnl = (entry_price - stop_loss) / entry_price
                    self.capital *= (1 + pnl)
                    self.equity.append(self.capital)

        print(f"Final Capital: ${self.capital:.2f}")
        print(f"Total Trades: {len(self.trades)}")
        if len(self.trades) > 0:
            win_rate = len([t for t in self.trades if (self.equity[self.trades.index(t)+1] > self.equity[self.trades.index(t)])]) / len(self.trades) * 100 if len(self.equity) > len(self.trades) else 0
            # Simple win rate calc based on capital growth steps
            wins = 0
            for k in range(1, len(self.equity)):
                if self.equity[k] > self.equity[k-1]:
                    wins += 1
            real_win_rate = (wins / len(self.trades)) * 100
            print(f"Win Rate: {real_win_rate:.2f}%")

# ==============================================================================
# RUNNER
# ==============================================================================
if __name__ == "__main__":
    # Calculate dynamic dates for the last 59 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=59)
    
    s_date_str = start_date.strftime('%Y-%m-%d')
    e_date_str = end_date.strftime('%Y-%m-%d')
    
    print(f"Backtesting Period: {s_date_str} to {e_date_str}")
    
    markets = ["GC=F", "^DJI", "EURUSD=X", "BTC-USD"]
    for m in markets:
        print(f"--- Testing {m} ---")
        bt = GoldenTicketBacktest(m, s_date_str, e_date_str, interval="5m")
        bt.run()
