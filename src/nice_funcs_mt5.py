"""
🌙 Moon Dev's MetaTrader5 Functions - Forex Trading Utilities
Built with love by Moon Dev 🚀

IMPORTANT: This module requires MetaTrader5 to be installed and running on Windows.
For Linux users, consider using a REST API bridge or running on Windows VM.
"""

from src.config import *
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
from termcolor import colored, cprint
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import MetaTrader5, handle gracefully if not available
MT5_AVAILABLE = False
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
    cprint("✅ MetaTrader5 module loaded successfully", "green")
except ImportError:
    cprint("⚠️ MetaTrader5 module not available. Install on Windows: pip install MetaTrader5", "yellow")
    mt5 = None

# MT5 Connection Status
_mt5_initialized = False

def is_mt5_available():
    """Check if MT5 is available and can be used"""
    return MT5_AVAILABLE and mt5 is not None

def initialize_mt5(login=None, password=None, server=None):
    """
    Initialize connection to MetaTrader5
    If credentials not provided, will use existing terminal login

    Returns:
        bool: True if successful, False otherwise
    """
    global _mt5_initialized

    if not is_mt5_available():
        cprint("❌ MT5 not available on this system", "red")
        return False

    if _mt5_initialized:
        cprint("✅ MT5 already initialized", "green")
        return True

    # Initialize MT5
    if not mt5.initialize():
        cprint(f"❌ MT5 initialization failed: {mt5.last_error()}", "red")
        return False

    # If credentials provided, attempt login
    if login and password and server:
        if not mt5.login(login, password, server):
            cprint(f"❌ MT5 login failed: {mt5.last_error()}", "red")
            mt5.shutdown()
            return False
        cprint(f"✅ Logged into MT5 account {login} on {server}", "green")
    else:
        cprint("✅ Using existing MT5 terminal login", "green")

    _mt5_initialized = True
    return True

def shutdown_mt5():
    """Properly shutdown MT5 connection"""
    global _mt5_initialized
    if is_mt5_available() and _mt5_initialized:
        mt5.shutdown()
        _mt5_initialized = False
        cprint("👋 MT5 connection closed", "yellow")

def get_account_info():
    """
    Get account information

    Returns:
        dict: Account information including balance, equity, margin, etc.
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    account = mt5.account_info()
    if account is None:
        cprint(f"❌ Failed to get account info: {mt5.last_error()}", "red")
        return None

    account_dict = {
        'login': account.login,
        'balance': account.balance,
        'equity': account.equity,
        'margin': account.margin,
        'free_margin': account.margin_free,
        'margin_level': account.margin_level if account.margin > 0 else 0,
        'profit': account.profit,
        'currency': account.currency,
        'leverage': account.leverage,
        'server': account.server,
        'company': account.company,
    }

    return account_dict

def get_symbol_info(symbol):
    """
    Get detailed information about a trading symbol

    Args:
        symbol (str): Trading symbol (e.g., 'EURUSD', 'GBPUSD')

    Returns:
        dict: Symbol information or None if failed
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        cprint(f"❌ Symbol {symbol} not found", "red")
        return None

    # Enable symbol in MarketWatch if not visible
    if not symbol_info.visible:
        if not mt5.symbol_select(symbol, True):
            cprint(f"⚠️ Failed to enable {symbol}", "yellow")

    info_dict = {
        'symbol': symbol_info.name,
        'description': symbol_info.description,
        'point': symbol_info.point,
        'digits': symbol_info.digits,
        'spread': symbol_info.spread,
        'spread_float': symbol_info.spread_float,
        'volume_min': symbol_info.volume_min,
        'volume_max': symbol_info.volume_max,
        'volume_step': symbol_info.volume_step,
        'trade_contract_size': symbol_info.trade_contract_size,
        'trade_tick_value': symbol_info.trade_tick_value,
        'trade_tick_size': symbol_info.trade_tick_size,
        'swap_long': symbol_info.swap_long,
        'swap_short': symbol_info.swap_short,
        'margin_initial': symbol_info.margin_initial,
    }

    return info_dict

def get_current_price(symbol):
    """
    Get current bid/ask prices for a symbol

    Args:
        symbol (str): Trading symbol

    Returns:
        dict: {'bid': float, 'ask': float, 'spread': float, 'time': datetime}
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        cprint(f"❌ Failed to get price for {symbol}: {mt5.last_error()}", "red")
        return None

    return {
        'bid': tick.bid,
        'ask': tick.ask,
        'spread': tick.ask - tick.bid,
        'time': datetime.fromtimestamp(tick.time),
        'last': tick.last,
        'volume': tick.volume,
    }

def get_ohlcv_data(symbol, timeframe='H1', bars=100):
    """
    Get OHLCV candlestick data for a symbol

    Args:
        symbol (str): Trading symbol
        timeframe (str): Timeframe ('M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1', 'W1', 'MN1')
        bars (int): Number of bars to retrieve

    Returns:
        pandas.DataFrame: OHLCV data with columns [time, open, high, low, close, volume]
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    # Map timeframe strings to MT5 constants
    timeframe_map = {
        'M1': mt5.TIMEFRAME_M1,
        'M5': mt5.TIMEFRAME_M5,
        'M15': mt5.TIMEFRAME_M15,
        'M30': mt5.TIMEFRAME_M30,
        'H1': mt5.TIMEFRAME_H1,
        'H4': mt5.TIMEFRAME_H4,
        'D1': mt5.TIMEFRAME_D1,
        'W1': mt5.TIMEFRAME_W1,
        'MN1': mt5.TIMEFRAME_MN1,
    }

    mt5_timeframe = timeframe_map.get(timeframe.upper(), mt5.TIMEFRAME_H1)

    # Get bars
    rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, 0, bars)

    if rates is None or len(rates) == 0:
        cprint(f"❌ Failed to get OHLCV data for {symbol}: {mt5.last_error()}", "red")
        return None

    # Convert to DataFrame
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')

    return df

def calculate_position_size(symbol, account_risk_pct=1.0, sl_pips=None):
    """
    Calculate position size based on risk management rules

    Args:
        symbol (str): Trading symbol
        account_risk_pct (float): Percentage of account to risk (default 1%)
        sl_pips (float): Stop loss in pips (optional)

    Returns:
        float: Position size in lots
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    account = get_account_info()
    symbol_info = get_symbol_info(symbol)

    if not account or not symbol_info:
        return None

    # Calculate risk amount in account currency
    risk_amount = account['balance'] * (account_risk_pct / 100)

    # If no SL provided, use default risk
    if sl_pips is None:
        # Use minimum position size
        return symbol_info['volume_min']

    # Calculate position size based on SL
    point = symbol_info['point']
    tick_value = symbol_info['trade_tick_value']

    # Position size = Risk Amount / (SL in pips * point * tick_value)
    sl_value = sl_pips * point * tick_value
    position_size = risk_amount / sl_value if sl_value > 0 else symbol_info['volume_min']

    # Round to valid step
    volume_step = symbol_info['volume_step']
    position_size = round(position_size / volume_step) * volume_step

    # Ensure within min/max bounds
    position_size = max(symbol_info['volume_min'], min(position_size, symbol_info['volume_max']))

    return position_size

def market_buy(symbol, volume, sl_pips=None, tp_pips=None, comment="Moon Dev Buy"):
    """
    Place a market buy order

    Args:
        symbol (str): Trading symbol
        volume (float): Position size in lots
        sl_pips (float): Stop loss in pips (optional)
        tp_pips (float): Take profit in pips (optional)
        comment (str): Order comment

    Returns:
        dict: Order result with ticket, price, etc. or None if failed
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    # Get current price
    price_data = get_current_price(symbol)
    if not price_data:
        return None

    symbol_info = get_symbol_info(symbol)
    if not symbol_info:
        return None

    price = price_data['ask']
    point = symbol_info['point']

    # Calculate SL/TP prices
    sl_price = price - (sl_pips * point * 10) if sl_pips else 0.0
    tp_price = price + (tp_pips * point * 10) if tp_pips else 0.0

    # Prepare request
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": mt5.ORDER_TYPE_BUY,
        "price": price,
        "sl": sl_price,
        "tp": tp_price,
        "deviation": 20,
        "magic": 234000,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    # Send order
    result = mt5.order_send(request)

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        cprint(f"❌ Buy order failed: {result.retcode} - {result.comment}", "red")
        return None

    cprint(f"✅ BUY {volume} lots of {symbol} at {price}", "green")

    return {
        'ticket': result.order,
        'volume': result.volume,
        'price': result.price,
        'bid': result.bid,
        'ask': result.ask,
        'comment': result.comment,
        'retcode': result.retcode,
    }

def market_sell(symbol, volume, sl_pips=None, tp_pips=None, comment="Moon Dev Sell"):
    """
    Place a market sell order

    Args:
        symbol (str): Trading symbol
        volume (float): Position size in lots
        sl_pips (float): Stop loss in pips (optional)
        tp_pips (float): Take profit in pips (optional)
        comment (str): Order comment

    Returns:
        dict: Order result or None if failed
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    # Get current price
    price_data = get_current_price(symbol)
    if not price_data:
        return None

    symbol_info = get_symbol_info(symbol)
    if not symbol_info:
        return None

    price = price_data['bid']
    point = symbol_info['point']

    # Calculate SL/TP prices
    sl_price = price + (sl_pips * point * 10) if sl_pips else 0.0
    tp_price = price - (tp_pips * point * 10) if tp_pips else 0.0

    # Prepare request
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl_price,
        "tp": tp_price,
        "deviation": 20,
        "magic": 234000,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    # Send order
    result = mt5.order_send(request)

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        cprint(f"❌ Sell order failed: {result.retcode} - {result.comment}", "red")
        return None

    cprint(f"✅ SELL {volume} lots of {symbol} at {price}", "green")

    return {
        'ticket': result.order,
        'volume': result.volume,
        'price': result.price,
        'bid': result.bid,
        'ask': result.ask,
        'comment': result.comment,
        'retcode': result.retcode,
    }

def get_open_positions(symbol=None):
    """
    Get all open positions or positions for specific symbol

    Args:
        symbol (str): Optional - filter by symbol

    Returns:
        pandas.DataFrame: Open positions
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    if symbol:
        positions = mt5.positions_get(symbol=symbol)
    else:
        positions = mt5.positions_get()

    if positions is None or len(positions) == 0:
        return pd.DataFrame()

    # Convert to DataFrame
    df = pd.DataFrame(list(positions), columns=positions[0]._asdict().keys())
    df['time'] = pd.to_datetime(df['time'], unit='s')

    return df

def close_position(ticket):
    """
    Close a specific position by ticket number

    Args:
        ticket (int): Position ticket number

    Returns:
        dict: Close result or None if failed
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return None

    # Get position info
    positions = mt5.positions_get(ticket=ticket)
    if positions is None or len(positions) == 0:
        cprint(f"❌ Position {ticket} not found", "red")
        return None

    position = positions[0]

    # Determine close type (opposite of open)
    close_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY

    # Get current price
    price_data = get_current_price(position.symbol)
    if not price_data:
        return None

    price = price_data['bid'] if close_type == mt5.ORDER_TYPE_SELL else price_data['ask']

    # Prepare close request
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": position.symbol,
        "volume": position.volume,
        "type": close_type,
        "position": ticket,
        "price": price,
        "deviation": 20,
        "magic": 234000,
        "comment": "Moon Dev Close",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    # Send close order
    result = mt5.order_send(request)

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        cprint(f"❌ Close failed: {result.retcode} - {result.comment}", "red")
        return None

    cprint(f"✅ Closed position {ticket} for {position.symbol}", "green")

    return {
        'ticket': result.order,
        'volume': result.volume,
        'price': result.price,
        'profit': position.profit,
    }

def close_all_positions(symbol=None):
    """
    Close all open positions or all positions for a symbol

    Args:
        symbol (str): Optional - close only positions for this symbol

    Returns:
        list: List of close results
    """
    positions = get_open_positions(symbol)

    if positions is None or len(positions) == 0:
        cprint("ℹ️ No positions to close", "cyan")
        return []

    results = []
    for _, position in positions.iterrows():
        result = close_position(position['ticket'])
        if result:
            results.append(result)
        time.sleep(0.5)  # Small delay between closes

    return results

def get_position_pnl(symbol=None):
    """
    Calculate total profit/loss for open positions

    Args:
        symbol (str): Optional - calculate only for this symbol

    Returns:
        dict: {'total_profit': float, 'realized_profit': float, 'unrealized_profit': float}
    """
    positions = get_open_positions(symbol)

    if positions is None or len(positions) == 0:
        return {'total_profit': 0.0, 'realized_profit': 0.0, 'unrealized_profit': 0.0}

    unrealized_profit = positions['profit'].sum()

    return {
        'total_profit': unrealized_profit,
        'unrealized_profit': unrealized_profit,
        'realized_profit': 0.0,  # Would need to query history for realized P&L
    }

def get_available_symbols():
    """
    Get all available trading symbols

    Returns:
        list: List of symbol names
    """
    if not _mt5_initialized:
        if not initialize_mt5():
            return []

    symbols = mt5.symbols_get()
    if symbols is None:
        return []

    return [symbol.name for symbol in symbols]

# Main execution for testing
if __name__ == "__main__":
    cprint("\n🌙 Moon Dev MT5 Functions Test\n", "cyan")

    if not is_mt5_available():
        cprint("❌ MetaTrader5 not available. Please run on Windows with MT5 installed.", "red")
        sys.exit(1)

    # Initialize
    if not initialize_mt5():
        cprint("❌ Failed to initialize MT5", "red")
        sys.exit(1)

    # Test account info
    cprint("\n📊 Account Information:", "yellow")
    account = get_account_info()
    if account:
        for key, value in account.items():
            print(f"  {key}: {value}")

    # Test symbol info
    test_symbol = "EURUSD"
    cprint(f"\n💱 Symbol Info for {test_symbol}:", "yellow")
    symbol_info = get_symbol_info(test_symbol)
    if symbol_info:
        for key, value in symbol_info.items():
            print(f"  {key}: {value}")

    # Test current price
    cprint(f"\n💰 Current Price for {test_symbol}:", "yellow")
    price = get_current_price(test_symbol)
    if price:
        print(f"  Bid: {price['bid']}")
        print(f"  Ask: {price['ask']}")
        print(f"  Spread: {price['spread']}")

    # Test OHLCV data
    cprint(f"\n📈 OHLCV Data (last 10 H1 candles):", "yellow")
    ohlcv = get_ohlcv_data(test_symbol, 'H1', 10)
    if ohlcv is not None:
        print(ohlcv[['time', 'open', 'high', 'low', 'close', 'tick_volume']].tail())

    # Test open positions
    cprint("\n📋 Open Positions:", "yellow")
    positions = get_open_positions()
    if len(positions) > 0:
        print(positions[['ticket', 'symbol', 'type', 'volume', 'price_open', 'price_current', 'profit']])
    else:
        print("  No open positions")

    # Shutdown
    shutdown_mt5()
    cprint("\n✅ Test completed successfully!", "green")
