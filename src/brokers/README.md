# 🌙 Moon Dev's Multi-Broker Trading System

Unified broker abstraction layer for trading across multiple markets and exchanges.

## 📋 Overview

This module provides a **unified interface** for executing trades across different brokers and markets:

- **Solana DEX** - On-chain token trading via BirdEye API
- **HyperLiquid** - Perpetual futures trading
- **MetaTrader5** - Forex and CFD trading (Windows only)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│              Trading Agents                         │
│    (forex_agent, trading_agent, etc.)               │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│           BrokerFactory                             │
│     (Unified Broker Abstraction)                    │
└─────────────────────┬───────────────────────────────┘
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
    ┌─────────┐ ┌─────────┐ ┌─────────┐
    │ Solana  │ │ Hyper   │ │  MT5    │
    │ Broker  │ │ Liquid  │ │ Broker  │
    └─────────┘ └─────────┘ └─────────┘
          │           │           │
          ▼           ▼           ▼
    ┌─────────┐ ┌─────────┐ ┌─────────┐
    │BirdEye  │ │HL SDK   │ │MT5 API  │
    │  API    │ │         │ │         │
    └─────────┘ └─────────┘ └─────────┘
```

## 🚀 Quick Start

### Basic Usage

```python
from src.brokers.broker_factory import BrokerFactory

# Create a broker instance
broker = BrokerFactory.create_broker('mt5')  # or 'solana', 'hyperliquid', 'multi'

# Get account info
account = broker.get_account_info()
print(f"Balance: {account['balance']}")

# Get current price
price = broker.get_price('EURUSD')
print(f"EUR/USD: {price}")

# Place a buy order
result = broker.market_buy('EURUSD', 0.01, sl_pips=50, tp_pips=100)

# Get open positions
positions = broker.get_positions()

# Close a position
broker.close_position('EURUSD')
```

### Multi-Broker Trading

```python
from src.brokers.broker_factory import BrokerFactory, MultiBroker

# Create multi-broker instance (manages all brokers)
broker = MultiBroker()

# Get combined account info from all brokers
accounts = broker.get_account_info()
# Returns: {'solana': {...}, 'hyperliquid': {...}, 'mt5': {...}}

# Trade - automatically routes to correct broker
broker.market_buy('EURUSD', 0.01)  # → MT5
broker.market_buy('BTC', 100)      # → HyperLiquid
broker.market_buy('9BB6N...', 25)  # → Solana

# Get all positions across all brokers
all_positions = broker.get_positions()
```

## 📖 Broker Interfaces

### BaseBroker Methods

All brokers implement these standard methods:

```python
# Account & Balance
get_account_info() → dict

# Market Data
get_price(symbol) → float
get_ohlcv(symbol, timeframe, bars) → DataFrame

# Positions
get_positions(symbol=None) → DataFrame or dict

# Trading
market_buy(symbol, size, **kwargs) → dict
market_sell(symbol, size, **kwargs) → dict
close_position(symbol) → dict
close_all_positions() → list
```

## 🔧 Individual Brokers

### SolanaBroker

Trades tokens on Solana blockchain.

```python
from src.brokers.broker_factory import BrokerFactory

broker = BrokerFactory.create_broker('solana')

# Symbol = Solana token address (44 characters)
symbol = "9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump"

# Get token info
overview = broker.funcs['token_overview'](symbol)

# Buy $25 worth
broker.market_buy(symbol, 25)

# Close position
broker.close_position(symbol)
```

**Data Source:** BirdEye API
**Network:** Solana mainnet
**Assets:** SPL tokens

### HyperLiquidBroker

Trades perpetual futures on HyperLiquid.

```python
broker = BrokerFactory.create_broker('hyperliquid')

# Symbol = Crypto ticker (BTC, ETH, SOL, etc.)
symbol = "BTC"

# Open long position ($1000)
broker.market_buy(symbol, 1000)

# Open short position ($500)
broker.market_sell(symbol, 500)

# Close position
broker.close_position(symbol)
```

**Data Source:** HyperLiquid SDK
**Network:** Arbitrum
**Assets:** Crypto perpetuals with leverage

### MT5Broker

Trades forex and CFDs via MetaTrader5 (Windows only).

```python
broker = BrokerFactory.create_broker('mt5')

# Symbol = Forex pair (6 characters)
symbol = "EURUSD"

# Get symbol info
info = broker.funcs['get_symbol_info'](symbol)

# Buy 0.01 lots with 50 pip SL and 100 pip TP
broker.market_buy(symbol, 0.01, sl_pips=50, tp_pips=100)

# Sell 0.02 lots
broker.market_sell(symbol, 0.02, sl_pips=50, tp_pips=100)

# Close all positions for symbol
broker.close_position(symbol)
```

**Data Source:** MT5 Terminal
**Platform:** Windows only
**Assets:** Forex, indices, commodities, CFDs

## 🎯 Symbol Routing

MultiBroker automatically routes symbols to the correct broker:

```python
SYMBOL_BROKER_MAP = {
    # Crypto futures (short names) → HyperLiquid
    'BTC': 'hyperliquid',
    'ETH': 'hyperliquid',
    'SOL': 'hyperliquid',

    # Forex pairs (6 chars) → MT5
    'EURUSD': 'mt5',
    'GBPUSD': 'mt5',
    'USDJPY': 'mt5',

    # Long addresses → Solana
    # Anything with 40+ characters
}
```

Or use custom logic:
```python
def get_broker(symbol):
    if len(symbol) == 6 and symbol.isalpha():
        return 'mt5'  # Forex pair
    elif symbol in ['BTC', 'ETH', 'SOL']:
        return 'hyperliquid'  # Crypto futures
    else:
        return 'solana'  # Token address
```

## ⚙️ Configuration

### config.py Settings

```python
# Market selection
MARKET_MODE = 'multi'  # 'crypto', 'forex', or 'multi'

# Forex pairs
FOREX_PAIRS = ['EURUSD', 'GBPUSD', 'USDJPY', ...]

# MT5 settings
MT5_DEFAULT_LOT_SIZE = 0.01
MT5_RISK_PER_TRADE_PCT = 1.0
MT5_DEFAULT_SL_PIPS = 50
MT5_DEFAULT_TP_PIPS = 100

# Crypto settings
HYPERLIQUID_SYMBOLS = ['BTC', 'ETH', 'SOL']
MONITORED_TOKENS = ['token_address_1', 'token_address_2']
```

### Environment Variables

```bash
# Solana
BIRDEYE_API_KEY=your_birdeye_key
SOLANA_PRIVATE_KEY=your_solana_key

# HyperLiquid
HYPER_LIQUID_ETH_PRIVATE_KEY=your_eth_key

# MT5 (optional - uses terminal if not set)
MT5_LOGIN=
MT5_PASSWORD=
MT5_SERVER=
```

## 📊 Usage Examples

### Check Available Brokers

```python
from src.brokers.broker_factory import BrokerFactory

available = BrokerFactory.get_available_brokers()
print(f"Available: {available}")
# Output: ['solana', 'hyperliquid', 'mt5']
```

### Get Portfolio Summary

```python
multi = MultiBroker()

# Get balances from all brokers
accounts = multi.get_account_info()

total_balance = sum(acc['balance'] for acc in accounts.values())
print(f"Total Portfolio: ${total_balance:,.2f}")

# Get all open positions
positions = multi.get_positions()
for broker_name, pos_list in positions.items():
    print(f"\n{broker_name.upper()} Positions:")
    print(pos_list)
```

### Close Everything

```python
# Close all positions across all brokers
multi = MultiBroker()
results = multi.close_all_positions()

for broker_name, close_results in results.items():
    print(f"Closed {len(close_results)} positions on {broker_name}")
```

## 🛡️ Error Handling

Brokers handle errors gracefully:

```python
try:
    broker = BrokerFactory.create_broker('mt5')
except Exception as e:
    print(f"MT5 not available: {e}")
    # Falls back to other brokers or handles appropriately
```

Individual operations return `None` on failure:

```python
result = broker.market_buy('EURUSD', 0.01)
if result is None:
    print("Order failed - check logs")
else:
    print(f"Order success: {result}")
```

## 🔍 Testing

Test individual brokers:

```bash
# Test MT5 broker
python src/nice_funcs_mt5.py

# Test broker factory
python src/brokers/broker_factory.py
```

Test in code:

```python
if __name__ == "__main__":
    # Test broker creation
    broker = BrokerFactory.create_broker('mt5')

    # Test account connection
    account = broker.get_account_info()
    assert account is not None

    # Test price fetching
    price = broker.get_price('EURUSD')
    assert price > 0

    print("✅ All tests passed")
```

## 📚 Related Documentation

- **MT5 Setup**: See [docs/MT5_SETUP.md](../../docs/MT5_SETUP.md)
- **Forex Agent**: See [src/agents/forex_agent.py](../agents/forex_agent.py)
- **Config Guide**: See [src/config.py](../config.py)
- **Main README**: See [CLAUDE.md](../../CLAUDE.md)

## 🤝 Contributing

When adding a new broker:

1. Create broker class inheriting from `BaseBroker`
2. Implement all required methods
3. Add to `BrokerFactory.create_broker()`
4. Add detection to `BrokerFactory.get_available_brokers()`
5. Update symbol routing in `MultiBroker.get_broker()`
6. Add configuration to `config.py`
7. Document in this README

Example:

```python
class NewBroker(BaseBroker):
    def __init__(self):
        super().__init__('new_broker')
        # Initialize broker connection

    def get_account_info(self):
        # Implement account info
        pass

    # ... implement other methods
```

## ⚠️ Important Notes

1. **MT5 Windows-Only**: MetaTrader5 Python package only works on Windows
2. **API Keys Required**: Each broker needs appropriate API keys/credentials
3. **Risk Management**: Always use proper position sizing and stop losses
4. **Testing**: Test on demo accounts before live trading
5. **Error Handling**: Check return values - `None` means operation failed

## 🐛 Troubleshooting

### Broker Not Available

```python
available = BrokerFactory.get_available_brokers()
if 'mt5' not in available:
    print("MT5 not available - check Windows/installation")
```

### Connection Failures

- **MT5**: Ensure terminal is running and logged in
- **Solana**: Check BIRDEYE_API_KEY in .env
- **HyperLiquid**: Check HYPER_LIQUID_ETH_PRIVATE_KEY

### Import Errors

```python
try:
    from src.brokers.broker_factory import BrokerFactory
except ImportError as e:
    print(f"Module not found: {e}")
    # Check Python path and module location
```

---

Built with love by Moon Dev 🌙
Part of the Moon Dev AI Trading System
