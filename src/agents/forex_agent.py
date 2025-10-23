"""
🌙 Moon Dev's Forex Trading Agent 🌙

AI-powered forex trading agent for MetaTrader5

FEATURES:
- Multi-pair analysis across major forex pairs
- AI-driven trading decisions using LLM models
- Real-time market data from MT5
- Risk management with dynamic position sizing
- Session awareness (Asian, London, New York)
- Technical analysis (RSI, MA, ATR, etc.)
- Correlation analysis between pairs

TRADING MODES:
- Single Model: Fast execution with one AI model
- Swarm Mode: Consensus from multiple AI models (coming soon)

CONFIGURATION:
All settings configured in config.py:
- MARKET_MODE: Set to 'forex' or 'multi'
- FOREX_PAIRS: List of pairs to trade
- MT5_* settings: Position sizing, risk, spreads

Built with love by Moon Dev 🚀
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from termcolor import cprint, colored
import time
import json

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(project_root)

from src.config import *
from src.models.model_factory import ModelFactory
from src.brokers.broker_factory import BrokerFactory

class ForexAgent:
    """AI Trading Agent for Forex Markets via MetaTrader5"""

    def __init__(self):
        self.name = "Forex Agent"
        cprint(f"\n🌙 Initializing {self.name}...", "cyan")

        # Initialize broker
        try:
            self.broker = BrokerFactory.create_broker('mt5')
            cprint("✅ MT5 Broker connected", "green")
        except Exception as e:
            cprint(f"❌ Failed to initialize MT5 broker: {e}", "red")
            cprint("⚠️ Make sure MT5 is installed and running on Windows", "yellow")
            raise

        # Initialize AI model
        self.model = ModelFactory.create_model('anthropic')  # Default to Claude
        cprint(f"✅ AI Model initialized: {AI_MODEL}", "green")

        # Data storage
        self.data_dir = os.path.join(project_root, 'src', 'data', 'forex_agent')
        os.makedirs(self.data_dir, exist_ok=True)

        # Trading session times (UTC)
        self.sessions = MT5_TRADING_SESSIONS

    def get_current_session(self):
        """Determine current forex trading session"""
        current_hour = datetime.utcnow().hour

        active_sessions = []
        for session, (start, end) in self.sessions.items():
            if start <= current_hour < end:
                active_sessions.append(session)

        if len(active_sessions) == 0:
            return "off-hours"
        elif len(active_sessions) == 1:
            return active_sessions[0]
        else:
            return f"{active_sessions[0]}/{active_sessions[1]} overlap"

    def analyze_pair(self, pair):
        """
        Analyze a forex pair and make trading decision

        Args:
            pair (str): Forex pair symbol (e.g., 'EURUSD')

        Returns:
            dict: Analysis result with decision
        """
        cprint(f"\n📊 Analyzing {pair}...", "cyan")

        try:
            # Get account info
            account = self.broker.get_account_info()
            if not account:
                cprint(f"❌ Failed to get account info", "red")
                return None

            # Get current price
            price = self.broker.get_price(pair)
            if not price:
                cprint(f"❌ Failed to get price for {pair}", "red")
                return None

            # Get OHLCV data
            ohlcv = self.broker.get_ohlcv(pair, DATA_TIMEFRAME, 100)
            if ohlcv is None or len(ohlcv) == 0:
                cprint(f"❌ Failed to get OHLCV data for {pair}", "red")
                return None

            # Calculate technical indicators
            df = self.calculate_indicators(ohlcv)

            # Get existing position
            positions = self.broker.get_positions(pair)
            has_position = positions is not None and len(positions) > 0

            # Prepare market context
            context = self.prepare_market_context(pair, df, price, account, has_position)

            # Get AI decision
            decision = self.get_ai_decision(pair, context)

            # Add metadata
            decision['pair'] = pair
            decision['price'] = price
            decision['timestamp'] = datetime.now().isoformat()
            decision['session'] = self.get_current_session()
            decision['has_position'] = has_position

            # Save analysis
            self.save_analysis(decision)

            return decision

        except Exception as e:
            cprint(f"❌ Error analyzing {pair}: {e}", "red")
            import traceback
            traceback.print_exc()
            return None

    def calculate_indicators(self, df):
        """Calculate technical indicators for forex analysis"""
        try:
            import pandas_ta as ta

            # Moving Averages
            df['MA20'] = df['close'].rolling(window=20).mean()
            df['MA50'] = df['close'].rolling(window=50).mean()

            # RSI
            df['RSI'] = ta.rsi(df['close'], length=14)

            # ATR (for volatility)
            df['ATR'] = ta.atr(df['high'], df['low'], df['close'], length=14)

            # MACD
            macd = ta.macd(df['close'])
            if macd is not None:
                df = pd.concat([df, macd], axis=1)

            # Bollinger Bands
            bbands = ta.bbands(df['close'], length=20)
            if bbands is not None:
                df = pd.concat([df, bbands], axis=1)

            return df

        except Exception as e:
            cprint(f"⚠️ Error calculating indicators: {e}", "yellow")
            return df

    def prepare_market_context(self, pair, df, price, account, has_position):
        """Prepare market context for AI analysis"""

        # Get latest values
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        # Calculate price changes
        change_1h = ((latest['close'] - prev['close']) / prev['close'] * 100) if 'close' in prev else 0
        change_24h = ((latest['close'] - df.iloc[-24]['close']) / df.iloc[-24]['close'] * 100) if len(df) >= 24 else 0

        # Determine trend
        if latest['close'] > latest['MA20'] and latest['MA20'] > latest['MA50']:
            trend = "BULLISH"
        elif latest['close'] < latest['MA20'] and latest['MA20'] < latest['MA50']:
            trend = "BEARISH"
        else:
            trend = "NEUTRAL"

        # RSI status
        rsi = latest['RSI'] if 'RSI' in latest else 50
        if rsi > 70:
            rsi_status = "OVERBOUGHT"
        elif rsi < 30:
            rsi_status = "OVERSOLD"
        else:
            rsi_status = "NEUTRAL"

        # Prepare summary DataFrame for display
        summary_df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume', 'MA20', 'MA50', 'RSI']].tail(20)

        context = {
            'pair': pair,
            'current_price': price,
            'session': self.get_current_session(),
            'trend': trend,
            'rsi': rsi,
            'rsi_status': rsi_status,
            'atr': latest['ATR'] if 'ATR' in latest else 0,
            'change_1h': change_1h,
            'change_24h': change_24h,
            'ma20': latest['MA20'],
            'ma50': latest['MA50'],
            'account_balance': account['balance'],
            'account_equity': account['equity'],
            'account_currency': account['currency'],
            'has_position': has_position,
            'ohlcv_summary': summary_df.to_string(),
        }

        return context

    def get_ai_decision(self, pair, context):
        """Get trading decision from AI model"""

        # Prepare prompt
        system_prompt = """You are Moon Dev's Forex Trading AI Assistant 🌙

Analyze the forex market data and make a trading decision.

Consider:
1. Trend direction (MA20, MA50 alignment)
2. RSI levels (overbought/oversold)
3. Current trading session (volatility patterns)
4. ATR (volatility for stop loss sizing)
5. Recent price action
6. Risk/reward ratio

Respond with EXACTLY this JSON format:
{
    "action": "BUY" or "SELL" or "NOTHING",
    "confidence": 0-100,
    "reasoning": "Brief explanation",
    "suggested_sl_pips": number,
    "suggested_tp_pips": number,
    "risk_level": "LOW" or "MEDIUM" or "HIGH"
}

Trading Rules:
- BUY: Open long position (expect price to rise)
- SELL: Open short position (expect price to fall)
- NOTHING: No trade / hold current position
- Always provide stop loss and take profit suggestions
- Consider session volatility in pip calculations
"""

        user_content = f"""
Analyze {pair}:

📊 Market Data:
- Current Price: {context['current_price']}
- Session: {context['session']}
- Trend: {context['trend']}
- RSI: {context['rsi']:.2f} ({context['rsi_status']})
- ATR: {context['atr']:.5f}
- MA20: {context['ma20']:.5f}
- MA50: {context['ma50']:.5f}

📈 Price Changes:
- 1 Hour: {context['change_1h']:.2f}%
- 24 Hours: {context['change_24h']:.2f}%

💰 Account:
- Balance: {context['account_balance']:.2f} {context['account_currency']}
- Equity: {context['account_equity']:.2f} {context['account_currency']}
- Current Position: {'YES' if context['has_position'] else 'NO'}

📊 Recent OHLCV Data (last 20 bars):
{context['ohlcv_summary']}

What's your trading decision?
"""

        try:
            cprint("🤖 Consulting AI...", "yellow")
            response = self.model.generate_response(
                system_prompt=system_prompt,
                user_content=user_content,
                temperature=AI_TEMPERATURE,
                max_tokens=AI_MAX_TOKENS
            )

            # Parse JSON response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())
                cprint(f"✅ AI Decision: {decision['action']} (Confidence: {decision['confidence']}%)", "green")
                cprint(f"💭 Reasoning: {decision['reasoning']}", "cyan")
                return decision
            else:
                cprint("⚠️ Failed to parse AI response", "yellow")
                return {
                    'action': 'NOTHING',
                    'confidence': 0,
                    'reasoning': 'Failed to parse AI response',
                    'suggested_sl_pips': MT5_DEFAULT_SL_PIPS,
                    'suggested_tp_pips': MT5_DEFAULT_TP_PIPS,
                    'risk_level': 'HIGH'
                }

        except Exception as e:
            cprint(f"❌ AI Error: {e}", "red")
            return {
                'action': 'NOTHING',
                'confidence': 0,
                'reasoning': f'AI Error: {str(e)}',
                'suggested_sl_pips': MT5_DEFAULT_SL_PIPS,
                'suggested_tp_pips': MT5_DEFAULT_TP_PIPS,
                'risk_level': 'HIGH'
            }

    def execute_trade(self, pair, decision):
        """Execute trade based on AI decision"""

        if decision['action'] == 'NOTHING':
            cprint("⏸️ No trade action", "yellow")
            return None

        # Check confidence threshold
        if decision['confidence'] < 70:
            cprint(f"⚠️ Confidence too low ({decision['confidence']}%), skipping trade", "yellow")
            return None

        # Calculate position size
        try:
            from src.nice_funcs_mt5 import calculate_position_size
            volume = calculate_position_size(
                pair,
                account_risk_pct=MT5_RISK_PER_TRADE_PCT,
                sl_pips=decision.get('suggested_sl_pips', MT5_DEFAULT_SL_PIPS)
            )

            if volume is None:
                cprint("❌ Failed to calculate position size", "red")
                return None

            # Ensure within limits
            volume = min(volume, MT5_MAX_LOT_SIZE)
            volume = max(volume, MT5_DEFAULT_LOT_SIZE)

            cprint(f"📊 Position size: {volume} lots", "cyan")

        except Exception as e:
            cprint(f"⚠️ Using default lot size: {e}", "yellow")
            volume = MT5_DEFAULT_LOT_SIZE

        # Execute trade
        result = None
        if decision['action'] == 'BUY':
            cprint(f"🟢 Opening BUY position for {pair}...", "green")
            result = self.broker.market_buy(
                pair,
                volume,
                sl_pips=decision.get('suggested_sl_pips'),
                tp_pips=decision.get('suggested_tp_pips')
            )
        elif decision['action'] == 'SELL':
            cprint(f"🔴 Opening SELL position for {pair}...", "red")
            result = self.broker.market_sell(
                pair,
                volume,
                sl_pips=decision.get('suggested_sl_pips'),
                tp_pips=decision.get('suggested_tp_pips')
            )

        if result:
            cprint(f"✅ Trade executed: {result}", "green")
            decision['execution_result'] = result
        else:
            cprint("❌ Trade execution failed", "red")

        return result

    def save_analysis(self, decision):
        """Save analysis results to CSV"""
        try:
            csv_path = os.path.join(self.data_dir, 'analysis_history.csv')

            # Flatten decision dict
            row = {
                'timestamp': decision.get('timestamp', datetime.now().isoformat()),
                'pair': decision.get('pair', ''),
                'price': decision.get('price', 0),
                'session': decision.get('session', ''),
                'action': decision.get('action', ''),
                'confidence': decision.get('confidence', 0),
                'reasoning': decision.get('reasoning', ''),
                'sl_pips': decision.get('suggested_sl_pips', 0),
                'tp_pips': decision.get('suggested_tp_pips', 0),
                'risk_level': decision.get('risk_level', ''),
                'has_position': decision.get('has_position', False),
            }

            df = pd.DataFrame([row])

            # Append to CSV
            if os.path.exists(csv_path):
                df.to_csv(csv_path, mode='a', header=False, index=False)
            else:
                df.to_csv(csv_path, index=False)

        except Exception as e:
            cprint(f"⚠️ Failed to save analysis: {e}", "yellow")

    def run_analysis_cycle(self):
        """Run complete analysis cycle for all forex pairs"""
        cprint(f"\n🌙 {self.name} Starting Analysis Cycle", "white", "on_blue")
        cprint(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "cyan")
        cprint(f"📊 Session: {self.get_current_session()}", "cyan")

        # Get pairs to analyze
        if MARKET_MODE == 'forex' or MARKET_MODE == 'multi':
            pairs = FOREX_PAIRS
        else:
            cprint("⚠️ MARKET_MODE not set to 'forex' or 'multi'", "yellow")
            return

        cprint(f"📋 Analyzing {len(pairs)} forex pairs...", "cyan")

        results = []
        for pair in pairs:
            try:
                decision = self.analyze_pair(pair)
                if decision:
                    results.append(decision)

                    # Optionally execute trade (set to False for analysis-only mode)
                    EXECUTE_TRADES = True  # Set to False for paper trading
                    if EXECUTE_TRADES and decision['action'] != 'NOTHING':
                        self.execute_trade(pair, decision)

                time.sleep(1)  # Small delay between pairs

            except Exception as e:
                cprint(f"❌ Error processing {pair}: {e}", "red")
                continue

        # Summary
        cprint(f"\n📊 Analysis Summary:", "white", "on_blue")
        cprint(f"Total Pairs: {len(pairs)}", "cyan")
        cprint(f"Analyzed: {len(results)}", "green")

        buy_signals = len([r for r in results if r['action'] == 'BUY'])
        sell_signals = len([r for r in results if r['action'] == 'SELL'])
        nothing_signals = len([r for r in results if r['action'] == 'NOTHING'])

        cprint(f"BUY Signals: {buy_signals}", "green")
        cprint(f"SELL Signals: {sell_signals}", "red")
        cprint(f"NOTHING Signals: {nothing_signals}", "yellow")

        return results

    def run(self):
        """Main run loop"""
        try:
            self.run_analysis_cycle()
        except KeyboardInterrupt:
            cprint("\n👋 Forex Agent shutting down...", "yellow")
        except Exception as e:
            cprint(f"\n❌ Fatal error: {e}", "red")
            import traceback
            traceback.print_exc()


# Main execution
if __name__ == "__main__":
    cprint("\n🌙 Moon Dev Forex Agent Starting...\n", "white", "on_blue")

    try:
        agent = ForexAgent()
        agent.run()
    except Exception as e:
        cprint(f"\n❌ Failed to start Forex Agent: {e}", "red")
        cprint("⚠️ Make sure MT5 is installed and running on Windows", "yellow")
        import traceback
        traceback.print_exc()
        sys.exit(1)
