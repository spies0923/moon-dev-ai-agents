"""
🌙 Moon Dev's Broker Factory
Unified abstraction for trading across multiple brokers/exchanges
Built with love by Moon Dev 🚀

Supports:
- Solana DEX (via BirdEye API)
- HyperLiquid (perpetual futures)
- MetaTrader5 (forex)
"""

from src.config import MARKET_MODE
from termcolor import cprint
import sys

class BrokerFactory:
    """Factory pattern for creating broker instances"""

    @staticmethod
    def create_broker(broker_type=None):
        """
        Create a broker instance based on type

        Args:
            broker_type (str): 'solana', 'hyperliquid', 'mt5', or None (use config)

        Returns:
            Broker instance
        """
        if broker_type is None:
            broker_type = MARKET_MODE

        if broker_type == 'solana':
            return SolanaBroker()
        elif broker_type == 'hyperliquid':
            return HyperLiquidBroker()
        elif broker_type == 'mt5':
            return MT5Broker()
        elif broker_type == 'multi':
            return MultiBroker()
        else:
            raise ValueError(f"Unknown broker type: {broker_type}")

    @staticmethod
    def get_available_brokers():
        """Get list of available/configured brokers"""
        brokers = []

        # Check Solana
        try:
            from src.nice_funcs import BIRDEYE_API_KEY
            if BIRDEYE_API_KEY:
                brokers.append('solana')
        except:
            pass

        # Check HyperLiquid
        try:
            import os
            if os.getenv('HYPER_LIQUID_ETH_PRIVATE_KEY'):
                brokers.append('hyperliquid')
        except:
            pass

        # Check MT5
        try:
            from src.nice_funcs_mt5 import is_mt5_available
            if is_mt5_available():
                brokers.append('mt5')
        except:
            pass

        return brokers


class BaseBroker:
    """Base class for all brokers"""

    def __init__(self, name):
        self.name = name

    def get_account_info(self):
        """Get account balance and info"""
        raise NotImplementedError

    def get_price(self, symbol):
        """Get current price for symbol"""
        raise NotImplementedError

    def get_ohlcv(self, symbol, timeframe, bars):
        """Get OHLCV candlestick data"""
        raise NotImplementedError

    def get_positions(self, symbol=None):
        """Get open positions"""
        raise NotImplementedError

    def market_buy(self, symbol, size, **kwargs):
        """Place market buy order"""
        raise NotImplementedError

    def market_sell(self, symbol, size, **kwargs):
        """Place market sell order"""
        raise NotImplementedError

    def close_position(self, symbol):
        """Close position"""
        raise NotImplementedError

    def close_all_positions(self):
        """Close all positions"""
        raise NotImplementedError


class SolanaBroker(BaseBroker):
    """Solana DEX broker wrapper"""

    def __init__(self):
        super().__init__('solana')
        from src.nice_funcs import get_balance, token_overview, get_ohlcv_data, get_position
        from src.nice_funcs import market_buy as sol_buy, market_sell as sol_sell
        self.funcs = {
            'get_balance': get_balance,
            'token_overview': token_overview,
            'get_ohlcv_data': get_ohlcv_data,
            'get_position': get_position,
            'market_buy': sol_buy,
            'market_sell': sol_sell,
        }

    def get_account_info(self):
        balance = self.funcs['get_balance']()
        return {
            'broker': 'solana',
            'balance': balance,
            'currency': 'USDC',
        }

    def get_price(self, symbol):
        from src.nice_funcs import token_price
        return token_price(symbol)

    def get_ohlcv(self, symbol, timeframe='1H', bars=100):
        return self.funcs['get_ohlcv_data'](symbol, timeframe, bars)

    def get_positions(self, symbol=None):
        if symbol:
            return self.funcs['get_position'](symbol)
        # TODO: Implement get all positions for Solana
        return []

    def market_buy(self, symbol, size, **kwargs):
        return self.funcs['market_buy'](symbol, size)

    def market_sell(self, symbol, size, **kwargs):
        return self.funcs['market_sell'](symbol, size)

    def close_position(self, symbol):
        from src.nice_funcs import chunk_kill
        return chunk_kill(symbol)

    def close_all_positions(self):
        from src.nice_funcs import get_balance
        # TODO: Implement close all for Solana
        cprint("⚠️ Close all positions not fully implemented for Solana", "yellow")
        return []


class HyperLiquidBroker(BaseBroker):
    """HyperLiquid perpetual futures broker wrapper"""

    def __init__(self):
        super().__init__('hyperliquid')
        try:
            from src.nice_funcs_hl import get_account_value, get_user_state
            from src.nice_funcs_hl import market_open, market_close
            self.funcs = {
                'get_account_value': get_account_value,
                'get_user_state': get_user_state,
                'market_open': market_open,
                'market_close': market_close,
            }
        except ImportError as e:
            cprint(f"⚠️ HyperLiquid functions not available: {e}", "yellow")
            self.funcs = {}

    def get_account_info(self):
        if 'get_account_value' in self.funcs:
            account_value = self.funcs['get_account_value']()
            return {
                'broker': 'hyperliquid',
                'balance': account_value,
                'currency': 'USDC',
            }
        return None

    def get_price(self, symbol):
        # TODO: Implement price fetching for HyperLiquid
        return None

    def get_ohlcv(self, symbol, timeframe='1H', bars=100):
        # TODO: Implement OHLCV for HyperLiquid
        return None

    def get_positions(self, symbol=None):
        if 'get_user_state' in self.funcs:
            state = self.funcs['get_user_state']()
            return state.get('assetPositions', [])
        return []

    def market_buy(self, symbol, size, **kwargs):
        if 'market_open' in self.funcs:
            return self.funcs['market_open'](symbol, True, size)
        return None

    def market_sell(self, symbol, size, **kwargs):
        if 'market_open' in self.funcs:
            return self.funcs['market_open'](symbol, False, size)
        return None

    def close_position(self, symbol):
        if 'market_close' in self.funcs:
            return self.funcs['market_close'](symbol)
        return None

    def close_all_positions(self):
        positions = self.get_positions()
        results = []
        for pos in positions:
            symbol = pos.get('position', {}).get('coin')
            if symbol:
                result = self.close_position(symbol)
                if result:
                    results.append(result)
        return results


class MT5Broker(BaseBroker):
    """MetaTrader5 forex broker wrapper"""

    def __init__(self):
        super().__init__('mt5')
        try:
            from src.nice_funcs_mt5 import initialize_mt5, get_account_info, get_current_price
            from src.nice_funcs_mt5 import get_ohlcv_data, get_open_positions
            from src.nice_funcs_mt5 import market_buy as mt5_buy, market_sell as mt5_sell
            from src.nice_funcs_mt5 import close_position, close_all_positions

            # Initialize MT5
            if not initialize_mt5():
                raise ConnectionError("Failed to initialize MT5")

            self.funcs = {
                'get_account_info': get_account_info,
                'get_current_price': get_current_price,
                'get_ohlcv_data': get_ohlcv_data,
                'get_open_positions': get_open_positions,
                'market_buy': mt5_buy,
                'market_sell': mt5_sell,
                'close_position': close_position,
                'close_all_positions': close_all_positions,
            }
        except ImportError as e:
            cprint(f"⚠️ MT5 not available: {e}", "yellow")
            self.funcs = {}
        except ConnectionError as e:
            cprint(f"⚠️ MT5 connection failed: {e}", "yellow")
            self.funcs = {}

    def get_account_info(self):
        if 'get_account_info' in self.funcs:
            account = self.funcs['get_account_info']()
            if account:
                account['broker'] = 'mt5'
                return account
        return None

    def get_price(self, symbol):
        if 'get_current_price' in self.funcs:
            price_data = self.funcs['get_current_price'](symbol)
            if price_data:
                return (price_data['bid'] + price_data['ask']) / 2
        return None

    def get_ohlcv(self, symbol, timeframe='H1', bars=100):
        if 'get_ohlcv_data' in self.funcs:
            return self.funcs['get_ohlcv_data'](symbol, timeframe, bars)
        return None

    def get_positions(self, symbol=None):
        if 'get_open_positions' in self.funcs:
            return self.funcs['get_open_positions'](symbol)
        return []

    def market_buy(self, symbol, size, sl_pips=None, tp_pips=None, **kwargs):
        if 'market_buy' in self.funcs:
            return self.funcs['market_buy'](symbol, size, sl_pips, tp_pips)
        return None

    def market_sell(self, symbol, size, sl_pips=None, tp_pips=None, **kwargs):
        if 'market_sell' in self.funcs:
            return self.funcs['market_sell'](symbol, size, sl_pips, tp_pips)
        return None

    def close_position(self, symbol):
        # For MT5, we need ticket number, not symbol
        # Get positions for symbol and close them
        positions = self.get_positions(symbol)
        if positions is None or len(positions) == 0:
            return None

        results = []
        for _, pos in positions.iterrows():
            if 'close_position' in self.funcs:
                result = self.funcs['close_position'](pos['ticket'])
                if result:
                    results.append(result)

        return results

    def close_all_positions(self):
        if 'close_all_positions' in self.funcs:
            return self.funcs['close_all_positions']()
        return []


class MultiBroker(BaseBroker):
    """
    Multi-broker manager for trading across multiple brokers simultaneously
    """

    def __init__(self):
        super().__init__('multi')
        self.brokers = {}

        # Initialize all available brokers
        available = BrokerFactory.get_available_brokers()
        cprint(f"🌙 Available brokers: {', '.join(available)}", "cyan")

        for broker_name in available:
            try:
                broker = BrokerFactory.create_broker(broker_name)
                self.brokers[broker_name] = broker
                cprint(f"✅ {broker_name.upper()} broker initialized", "green")
            except Exception as e:
                cprint(f"⚠️ Failed to initialize {broker_name}: {e}", "yellow")

    def get_broker(self, symbol):
        """
        Determine which broker to use for a given symbol

        Args:
            symbol (str): Trading symbol

        Returns:
            BaseBroker: Appropriate broker instance
        """
        # Forex symbols (pairs) go to MT5
        if len(symbol) == 6 and symbol.isalpha():  # e.g., EURUSD, GBPUSD
            return self.brokers.get('mt5')

        # Crypto futures symbols with no special chars go to HyperLiquid
        if symbol in ['BTC', 'ETH', 'SOL', 'AVAX', 'ARB', 'OP']:
            return self.brokers.get('hyperliquid')

        # Long addresses are Solana tokens
        if len(symbol) > 20:
            return self.brokers.get('solana')

        # Default to solana
        return self.brokers.get('solana')

    def get_account_info(self):
        """Get combined account info from all brokers"""
        accounts = {}
        for name, broker in self.brokers.items():
            try:
                info = broker.get_account_info()
                if info:
                    accounts[name] = info
            except Exception as e:
                cprint(f"⚠️ Failed to get {name} account info: {e}", "yellow")
        return accounts

    def get_price(self, symbol):
        broker = self.get_broker(symbol)
        if broker:
            return broker.get_price(symbol)
        return None

    def get_ohlcv(self, symbol, timeframe='H1', bars=100):
        broker = self.get_broker(symbol)
        if broker:
            return broker.get_ohlcv(symbol, timeframe, bars)
        return None

    def get_positions(self, symbol=None):
        """Get positions from all brokers or specific symbol"""
        if symbol:
            broker = self.get_broker(symbol)
            if broker:
                return broker.get_positions(symbol)
            return []

        # Get from all brokers
        all_positions = {}
        for name, broker in self.brokers.items():
            try:
                positions = broker.get_positions()
                if positions is not None and len(positions) > 0:
                    all_positions[name] = positions
            except Exception as e:
                cprint(f"⚠️ Failed to get {name} positions: {e}", "yellow")

        return all_positions

    def market_buy(self, symbol, size, **kwargs):
        broker = self.get_broker(symbol)
        if broker:
            return broker.market_buy(symbol, size, **kwargs)
        return None

    def market_sell(self, symbol, size, **kwargs):
        broker = self.get_broker(symbol)
        if broker:
            return broker.market_sell(symbol, size, **kwargs)
        return None

    def close_position(self, symbol):
        broker = self.get_broker(symbol)
        if broker:
            return broker.close_position(symbol)
        return None

    def close_all_positions(self):
        """Close all positions across all brokers"""
        results = {}
        for name, broker in self.brokers.items():
            try:
                result = broker.close_all_positions()
                if result:
                    results[name] = result
            except Exception as e:
                cprint(f"⚠️ Failed to close {name} positions: {e}", "yellow")

        return results


# Main execution for testing
if __name__ == "__main__":
    cprint("\n🌙 Moon Dev Broker Factory Test\n", "cyan")

    # Show available brokers
    available = BrokerFactory.get_available_brokers()
    cprint(f"Available brokers: {', '.join(available)}", "green")

    # Test multi-broker
    try:
        multi = MultiBroker()
        account_info = multi.get_account_info()

        cprint("\n📊 Account Information:", "yellow")
        for broker_name, info in account_info.items():
            cprint(f"\n{broker_name.upper()}:", "cyan")
            for key, value in info.items():
                print(f"  {key}: {value}")

    except Exception as e:
        cprint(f"❌ Error: {e}", "red")
        import traceback
        traceback.print_exc()
