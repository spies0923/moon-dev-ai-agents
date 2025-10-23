"""
🌙 Moon Dev's Configuration File
Built with love by Moon Dev 🚀
"""

# 🔄 Market/Exchange Selection
EXCHANGE = 'solana'  # Options: 'solana', 'hyperliquid' (legacy - use MARKET_MODE instead)
MARKET_MODE = 'crypto'  # Options: 'crypto', 'forex', 'multi'
# - 'crypto': Trade only crypto (Solana or HyperLiquid based on EXCHANGE)
# - 'forex': Trade only forex pairs via MetaTrader5
# - 'multi': Trade both crypto AND forex simultaneously

# 💰 Trading Configuration
USDC_ADDRESS = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"  # Never trade or close
SOL_ADDRESS = "So11111111111111111111111111111111111111111"   # Never trade or close

# Create a list of addresses to exclude from trading/closing
EXCLUDED_TOKENS = [USDC_ADDRESS, SOL_ADDRESS]

# Token List for Trading 📋
# NOTE: Trading Agent now has its own token list - see src/agents/trading_agent.py lines 101-104
MONITORED_TOKENS = [
    # '9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump',    # 🌬️ FART
    # 'DitHyRMQiSDhn5cnKMJV2CDDt6sVct96YrECiM49pump'     # housecoin
]

# Moon Dev's Token Trading List 🚀
# Each token is carefully selected by Moon Dev for maximum moon potential! 🌙
tokens_to_trade = MONITORED_TOKENS  # Using the same list for trading

# ⚡ HyperLiquid Configuration
HYPERLIQUID_SYMBOLS = ['BTC', 'ETH', 'SOL']  # Symbols to trade on HyperLiquid perps
HYPERLIQUID_LEVERAGE = 5  # Default leverage for HyperLiquid trades (1-50)

# 💱 Forex/MT5 Configuration
FOREX_PAIRS = [
    'EURUSD',  # Euro / US Dollar
    'GBPUSD',  # British Pound / US Dollar
    'USDJPY',  # US Dollar / Japanese Yen
    'USDCHF',  # US Dollar / Swiss Franc
    'AUDUSD',  # Australian Dollar / US Dollar
    'USDCAD',  # US Dollar / Canadian Dollar
    'NZDUSD',  # New Zealand Dollar / US Dollar
    # Major crosses
    'EURJPY',  # Euro / Japanese Yen
    'GBPJPY',  # British Pound / Japanese Yen
    'EURGBP',  # Euro / British Pound
    'EURAUD',  # Euro / Australian Dollar
    'EURCAD',  # Euro / Canadian Dollar
    'GBPAUD',  # British Pound / Australian Dollar
    'AUDCAD',  # Australian Dollar / Canadian Dollar
    'AUDNZD',  # Australian Dollar / New Zealand Dollar
]

# MT5 Trading Settings
MT5_DEFAULT_LOT_SIZE = 0.01  # Default position size (agents can override)
MT5_MAX_LOT_SIZE = 1.0  # Maximum position size per trade
MT5_DEFAULT_SL_PIPS = 50  # Default stop loss in pips (agents can override)
MT5_DEFAULT_TP_PIPS = 100  # Default take profit in pips (agents can override)
MT5_RISK_PER_TRADE_PCT = 1.0  # Risk 1% of account per trade (agents can override)
MT5_MAX_SPREAD_PIPS = 5  # Maximum acceptable spread in pips
MT5_TRADING_SESSIONS = {
    'asian': (0, 9),     # 00:00 - 09:00 UTC
    'london': (8, 17),   # 08:00 - 17:00 UTC
    'newyork': (13, 22), # 13:00 - 22:00 UTC
}

# MT5 Connection Settings (optional - uses existing terminal login if not set)
MT5_LOGIN = None  # Set to account number if needed, or None to use terminal
MT5_PASSWORD = None  # Set to password if needed, or None to use terminal
MT5_SERVER = None  # Set to broker server if needed, or None to use terminal

# 🔄 Exchange-Specific Token Lists
# Use this to determine which tokens/symbols to trade based on active exchange/market
def get_active_tokens():
    """Returns the appropriate token/symbol list based on active market mode"""
    if MARKET_MODE == 'forex':
        return FOREX_PAIRS
    elif MARKET_MODE == 'multi':
        # Return all: crypto + forex
        tokens = []
        if EXCHANGE == 'hyperliquid':
            tokens.extend(HYPERLIQUID_SYMBOLS)
        else:
            tokens.extend(MONITORED_TOKENS)
        tokens.extend(FOREX_PAIRS)
        return tokens
    else:  # MARKET_MODE == 'crypto'
        if EXCHANGE == 'hyperliquid':
            return HYPERLIQUID_SYMBOLS
        else:
            return MONITORED_TOKENS

# Symbol to Broker Mapping (for multi-asset trading)
SYMBOL_BROKER_MAP = {
    # Crypto futures
    'BTC': 'hyperliquid',
    'ETH': 'hyperliquid',
    'SOL': 'hyperliquid',
    'AVAX': 'hyperliquid',
    'ARB': 'hyperliquid',
    'OP': 'hyperliquid',
    # Forex pairs (6-char pairs)
    'EURUSD': 'mt5',
    'GBPUSD': 'mt5',
    'USDJPY': 'mt5',
    'USDCHF': 'mt5',
    'AUDUSD': 'mt5',
    'USDCAD': 'mt5',
    'NZDUSD': 'mt5',
    'EURJPY': 'mt5',
    'GBPJPY': 'mt5',
    'EURGBP': 'mt5',
    'EURAUD': 'mt5',
    'EURCAD': 'mt5',
    'GBPAUD': 'mt5',
    'AUDCAD': 'mt5',
    'AUDNZD': 'mt5',
    # All other long addresses default to Solana
}

# Token and wallet settings
symbol = '9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump'
address = '4wgfCBf2WwLSRKLef9iW7JXZ2AfkxUxGM4XcKpHm3Sin' # YOUR WALLET ADDRESS HERE

# Position sizing 🎯
usd_size = 25  # Size of position to hold
max_usd_order_size = 3  # Max order size
tx_sleep = 30  # Sleep between transactions
slippage = 199  # Slippage settings

# Risk Management Settings 🛡️
CASH_PERCENTAGE = 20  # Minimum % to keep in USDC as safety buffer (0-100)
MAX_POSITION_PERCENTAGE = 30  # Maximum % allocation per position (0-100)
STOPLOSS_PRICE = 1 # NOT USED YET 1/5/25    
BREAKOUT_PRICE = .0001 # NOT USED YET 1/5/25
SLEEP_AFTER_CLOSE = 600  # Prevent overtrading

MAX_LOSS_GAIN_CHECK_HOURS = 12  # How far back to check for max loss/gain limits (in hours)
SLEEP_BETWEEN_RUNS_MINUTES = 15  # How long to sleep between agent runs 🕒


# Max Loss/Gain Settings FOR RISK AGENT 1/5/25
USE_PERCENTAGE = False  # If True, use percentage-based limits. If False, use USD-based limits

# USD-based limits (used if USE_PERCENTAGE is False)
MAX_LOSS_USD = 25  # Maximum loss in USD before stopping trading
MAX_GAIN_USD = 25 # Maximum gain in USD before stopping trading

# USD MINIMUM BALANCE RISK CONTROL
MINIMUM_BALANCE_USD = 50  # If balance falls below this, risk agent will consider closing all positions
USE_AI_CONFIRMATION = True  # If True, consult AI before closing positions. If False, close immediately on breach

# Percentage-based limits (used if USE_PERCENTAGE is True)
MAX_LOSS_PERCENT = 5  # Maximum loss as percentage (e.g., 20 = 20% loss)
MAX_GAIN_PERCENT = 5  # Maximum gain as percentage (e.g., 50 = 50% gain)

# Transaction settings ⚡
slippage = 199  # 500 = 5% and 50 = .5% slippage
PRIORITY_FEE = 100000  # ~0.02 USD at current SOL prices
orders_per_open = 3  # Multiple orders for better fill rates

# Market maker settings 📊
buy_under = .0946
sell_over = 1

# Data collection settings 📈
DAYSBACK_4_DATA = 3
DATA_TIMEFRAME = '1H'  # 1m, 3m, 5m, 15m, 30m, 1H, 2H, 4H, 6H, 8H, 12H, 1D, 3D, 1W, 1M
SAVE_OHLCV_DATA = False  # 🌙 Set to True to save data permanently, False will only use temp data during run

# AI Model Settings 🤖
AI_MODEL = "claude-3-haiku-20240307"  # Model Options:
                                     # - claude-3-haiku-20240307 (Fast, efficient Claude model)
                                     # - claude-3-sonnet-20240229 (Balanced Claude model)
                                     # - claude-3-opus-20240229 (Most powerful Claude model)
AI_MAX_TOKENS = 1024  # Max tokens for response
AI_TEMPERATURE = 0.7  # Creativity vs precision (0-1)

# Trading Strategy Agent Settings - MAY NOT BE USED YET 1/5/25
ENABLE_STRATEGIES = True  # Set this to True to use strategies
STRATEGY_MIN_CONFIDENCE = 0.7  # Minimum confidence to act on strategy signals

# Sleep time between main agent runs
SLEEP_BETWEEN_RUNS_MINUTES = 15  # How long to sleep between agent runs 🕒

# in our nice_funcs in token over view we look for minimum trades last hour
MIN_TRADES_LAST_HOUR = 2


# Real-Time Clips Agent Settings 🎬
REALTIME_CLIPS_ENABLED = True
REALTIME_CLIPS_OBS_FOLDER = '/Volumes/Moon 26/OBS'  # Your OBS recording folder
REALTIME_CLIPS_AUTO_INTERVAL = 120  # Check every N seconds (120 = 2 minutes)
REALTIME_CLIPS_LENGTH = 2  # Minutes to analyze per check
REALTIME_CLIPS_AI_MODEL = 'groq'  # Model type: groq, openai, claude, deepseek, xai, ollama
REALTIME_CLIPS_AI_MODEL_NAME = None  # None = use default for model type
REALTIME_CLIPS_TWITTER = True  # Auto-open Twitter compose after clip

# Future variables (not active yet) 🔮
sell_at_multiple = 3
USDC_SIZE = 1
limit = 49
timeframe = '15m'
stop_loss_perctentage = -.24
EXIT_ALL_POSITIONS = False
DO_NOT_TRADE_LIST = ['777']
CLOSED_POSITIONS_TXT = '777'
minimum_trades_in_last_hour = 777
