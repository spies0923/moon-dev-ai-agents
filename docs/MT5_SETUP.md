# 🌙 MetaTrader5 Forex Trading Setup Guide

This guide explains how to set up and use the forex trading features with MetaTrader5 (MT5).

## ⚠️ Important Requirements

**MetaTrader5 Python package is Windows-only**. You have three options:

### Option 1: Run on Windows (Recommended)
- Install MT5 terminal on Windows
- Install Python on Windows
- Run the entire trading system on Windows

### Option 2: Hybrid Setup (Linux + Windows)
- Keep crypto trading on Linux/Mac
- Run forex agent separately on Windows machine
- Use shared database/files for coordination

### Option 3: API Bridge (Advanced)
- Set up REST API or ZeroMQ bridge from Linux → Windows MT5
- More complex but allows full Linux operation

## 📥 Installation Steps (Windows)

### 1. Install MetaTrader5 Terminal

1. Download MT5 from your broker's website
2. Install and open MT5 terminal
3. Login to your trading account
4. Ensure MT5 terminal stays running (minimized is fine)

### 2. Install Python Package

```bash
# On Windows with Python installed
pip install MetaTrader5
```

Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

Note: The MetaTrader5 package will fail to install on Linux/Mac. This is expected.

### 3. Verify Connection

Test your MT5 connection:

```bash
python src/nice_funcs_mt5.py
```

This will:
- Connect to your running MT5 terminal
- Display account information
- Show available symbols
- Fetch sample price data

## ⚙️ Configuration

### 1. Update `src/config.py`

```python
# Set market mode
MARKET_MODE = 'forex'  # or 'multi' to trade both crypto and forex

# Configure forex pairs
FOREX_PAIRS = [
    'EURUSD',
    'GBPUSD',
    'USDJPY',
    # ... add more pairs
]

# Adjust risk settings
MT5_DEFAULT_LOT_SIZE = 0.01  # Starting position size
MT5_RISK_PER_TRADE_PCT = 1.0  # Risk 1% per trade
MT5_DEFAULT_SL_PIPS = 50  # Default stop loss
MT5_DEFAULT_TP_PIPS = 100  # Default take profit
```

### 2. Enable Forex Agent in `src/main.py`

```python
ACTIVE_AGENTS = {
    'forex': True,  # Enable forex trading
    'trading': False,  # Disable crypto if only trading forex
    # ... other agents
}
```

### 3. Configure Environment Variables (Optional)

If you want to programmatically login to MT5 (instead of using terminal login):

Create `.env` file:
```bash
MT5_LOGIN=12345678
MT5_PASSWORD=your_password
MT5_SERVER=YourBroker-Server
```

**Note:** Most users should leave these empty and use the MT5 terminal's existing login.

## 🚀 Running the Forex Agent

### Standalone Mode
Run forex agent independently:
```bash
python src/agents/forex_agent.py
```

### Integrated Mode
Run as part of main orchestrator:
```bash
python src/main.py
```

The forex agent will:
1. Connect to your MT5 terminal
2. Analyze configured forex pairs
3. Make AI-driven trading decisions
4. Execute trades with proper risk management
5. Save analysis results to `src/data/forex_agent/`

## 📊 Understanding Forex Trading

### Position Sizing

The agent calculates position size based on:
- Account balance
- Risk percentage (default 1%)
- Stop loss distance in pips
- Pair-specific contract size

Example:
```python
# Risk $100 on a trade with 50 pip stop loss
# EUR/USD @ $10/pip = 0.2 lots
# Position size automatically calculated
```

### Trading Sessions

The agent is aware of forex sessions:
- **Asian Session**: 00:00 - 09:00 UTC (lower volatility)
- **London Session**: 08:00 - 17:00 UTC (high volatility)
- **New York Session**: 13:00 - 22:00 UTC (high volatility)

Session overlaps (London/New York) typically have highest liquidity.

### Stop Loss & Take Profit

The AI suggests SL/TP based on:
- ATR (Average True Range) for volatility
- Support/resistance levels
- Risk/reward ratios
- Current market conditions

## 🎯 Trading Strategies

The AI analyzes multiple factors:

**Technical Analysis:**
- Moving Averages (MA20, MA50)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- ATR (Average True Range)

**Market Context:**
- Current trading session
- Spread conditions
- Volatility levels
- Trend direction

**Decision Making:**
- BUY: Open long position (expect price rise)
- SELL: Open short position (expect price fall)
- NOTHING: No trade / hold position

## 📈 Multi-Asset Trading (Crypto + Forex)

To trade both crypto and forex simultaneously:

```python
# In config.py
MARKET_MODE = 'multi'

# In main.py
ACTIVE_AGENTS = {
    'trading': True,  # Crypto trading
    'forex': True,    # Forex trading
    'risk': True,     # Risk management for both
}
```

The system will:
- Route crypto orders to Solana/HyperLiquid
- Route forex orders to MT5
- Manage risk across all positions
- Run analysis cycles for both markets

## 🛡️ Risk Management

### Account Protection
- Maximum risk per trade (configurable)
- Position size limits
- Spread checks (rejects wide spreads)
- Confidence thresholds (minimum 70% for execution)

### Stop Loss Settings
- Dynamic calculation based on ATR
- Respects broker minimum distances
- Adjustable per-pair if needed

### Portfolio Management
- Works with existing risk agent
- Tracks combined crypto + forex exposure
- Respects maximum loss/gain limits

## 📝 Data & Logging

### Analysis History
All trades and decisions saved to:
```
src/data/forex_agent/analysis_history.csv
```

Includes:
- Timestamp
- Pair
- Action (BUY/SELL/NOTHING)
- Confidence level
- AI reasoning
- SL/TP values
- Session info

### MT5 Terminal
You can monitor trades in MT5 terminal:
- Open the Terminal window (Ctrl+T)
- View Trade tab for open positions
- Check History for closed trades
- All trades tagged with "Moon Dev" comment

## 🔧 Troubleshooting

### "MT5 not available" Error
- **Cause**: Running on Linux/Mac or MT5 package not installed
- **Fix**: Run on Windows with MT5 installed

### "Failed to initialize MT5" Error
- **Cause**: MT5 terminal not running or connection issue
- **Fix**: Open MT5 terminal and ensure it's logged in

### "Symbol not found" Error
- **Cause**: Pair not available from your broker
- **Fix**: Remove unavailable pairs from `FOREX_PAIRS` in config.py

### "Invalid volume" Error
- **Cause**: Position size outside broker limits
- **Fix**: Adjust `MT5_DEFAULT_LOT_SIZE` or check broker specifications

### Spread Too Wide
- **Cause**: Off-market hours or low liquidity
- **Fix**: Adjust `MT5_MAX_SPREAD_PIPS` or trade during major sessions

## 💡 Best Practices

1. **Start Small**: Begin with minimum lot sizes (0.01)
2. **Test First**: Run in analysis-only mode before live trading
3. **Monitor Sessions**: Focus on liquid sessions (London/NY)
4. **Check Spreads**: Ensure spreads are reasonable before trading
5. **Backtest**: Use RBI agent to backtest forex strategies
6. **Risk Management**: Never risk more than 1-2% per trade
7. **Keep Terminal Running**: MT5 must stay open for Python access
8. **Verify Execution**: Check MT5 terminal to confirm trades

## 🎓 Learning Resources

- **MT5 Documentation**: https://www.mql5.com/en/docs
- **Forex Education**: BabyPips School of Pipsology
- **Technical Analysis**: Trading View education section
- **Risk Management**: Moon Dev YouTube channel

## 🆘 Getting Help

If you encounter issues:
1. Check MT5 terminal is running and logged in
2. Verify Python environment has MetaTrader5 package
3. Review error messages in console
4. Check `src/data/forex_agent/` for analysis logs
5. Join Moon Dev Discord for community support

---

Built with love by Moon Dev 🌙
For educational purposes only. Trade at your own risk.
