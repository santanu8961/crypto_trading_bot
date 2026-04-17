"""Trading Engine - Main Orchestrator

Combines all modules and executes the core trading cycle.
"""

import logging
import os
import signal
import time
from datetime import datetime
from typing import Optional

from src.config_new import Config
from src.api_client import CoinDCXClient
from src.market_data import MarketDataAnalyzer
from src.strategy import get_strategy, Signal
from src.risk_manager import RiskManager
from src.order_manager import OrderManager
from src.portfolio_manager import PortfolioManager, Position
from src.database import Database
from src.wallet_tracker import WalletTracker

# Use the same logger hierarchy as main module for proper propagation
logger = logging.getLogger('trading_bot.trading_engine')


class TradingEngine:
    """Main trading orchestrator"""
    
    def __init__(self, config: Config, mode: str = 'paper', paper_balance: float = None, live_amount: float = None):
        self.config = config
        self.mode = mode
        self._paper_balance = paper_balance
        self._live_amount = live_amount  # Legacy support (deprecated for live trading)
        self.running = True
        
        self.api_client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)
        self.market_data = MarketDataAnalyzer(self.api_client)
        self.risk_manager = RiskManager(config)
        self.order_manager = OrderManager(self.api_client)
        self.portfolio = PortfolioManager(self.api_client)
        self.database = Database(config.DATABASE_PATH)
        self.wallet_tracker = WalletTracker(self.api_client)  # Real wallet balance tracking
        
        self.cycle_count = 0
        self.starting_balance = 0.0
        
        logger.info(f"TradingEngine initialized in {mode} mode")
    
    def initialize(self) -> bool:
        """Initialize engine - Fetch real wallet balance and coin holdings"""
        try:
            if self.mode == 'paper':
                # Paper trading: use simulated balance
                balance_currency = 'INR'
                balance_amount = self._paper_balance if self._paper_balance else float(os.getenv('PAPER_BALANCE', '500000'))
                self.portfolio.balances = {balance_currency: balance_amount}
                self.starting_balance = balance_amount
                logger.info(f"📄 Paper Trading Mode: Starting balance ₹{balance_amount:,.0f}")
            else:
                # Live Trading: ALWAYS fetch real wallet balance from CoinDCX
                logger.info("🔄 Fetching real wallet balance from CoinDCX API...")
                success, error = self.wallet_tracker.fetch_wallet_balance()
                
                if not success:
                    logger.error(f"❌ Failed to fetch wallet balance: {error}")
                    return False
                
                # Get INR balance (base currency for trading)
                self.starting_balance = self.wallet_tracker.get_inr_balance()
                
                if self.starting_balance == 0:
                    logger.error("❌ Account has zero INR balance - cannot trade")
                    return False
                
                # Print wallet summary
                self.wallet_tracker.print_wallet_summary()
                
                logger.info(f"✅ Live Trading: Starting with real account balance = ₹{self.starting_balance:,.2f}")
                logger.info(f"📊 Coin Holdings: {len(self.wallet_tracker.coin_holdings)} currencies tracked")
            
            self.risk_manager.reset_daily_metrics(self.starting_balance)
            
            # Restore persisted positions from database
            self._restore_positions()
            
            logger.info(f"Starting balance: ₹{self.starting_balance:,.2f}")
            return True
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            return False
    
    def _restore_positions(self) -> None:
        """Restore open positions from database on startup"""
        try:
            open_positions = self.database.get_open_positions()
            for pos_data in open_positions:
                position = Position(
                    market=pos_data['market'],
                    side=pos_data['side'],
                    quantity=pos_data['quantity'],
                    entry_price=pos_data['entry_price'],
                    entry_time=datetime.fromisoformat(pos_data.get('entry_time', datetime.now().isoformat())),
                    stop_loss_price=pos_data['stop_loss_price'],
                    take_profit_price=pos_data['take_profit_price'],
                    order_id=pos_data.get('id', '')
                )
                self.portfolio.positions[position.market] = position
                logger.info(f"Restored position: {position.market} {position.side} {position.quantity:.8f} @₹{position.entry_price:,.2f}")
            if open_positions:
                logger.info(f"Restored {len(open_positions)} open position(s) from database")
            # If micro trading is enabled, apply micro TP/SL overrides to restored positions
            if getattr(self.config, 'MICRO_TRADING_ENABLED', False):
                try:
                    self._apply_micro_to_all_positions()
                except Exception as e:
                    logger.warning(f"Failed to apply micro overrides to restored positions: {e}")
        except Exception as e:
            logger.warning(f"Could not restore positions: {e}")

    def _apply_micro_to_position(self, position: Position) -> bool:
        """Apply micro-mode TP/SL override to a single Position in-memory and persist it.

        Returns True if the position was modified and persisted.
        """
        changed = False
        micro_tp = getattr(self.config, 'MICRO_TP_PCT', None)
        micro_sl = getattr(self.config, 'MICRO_SL_PCT', None)
        min_sl = getattr(self.config, 'MIN_SL_DISTANCE', 0.01)

        # Calculate new TP
        if micro_tp is not None:
            if position.side == 'buy':
                new_tp = position.entry_price * (1 + micro_tp)
            else:
                new_tp = position.entry_price * (1 - micro_tp)
            if abs(position.take_profit_price - new_tp) > 1e-8:
                position.take_profit_price = new_tp
                changed = True

        # Calculate new SL (respect minimum SL distance)
        if micro_sl is not None:
            if position.side == 'buy':
                desired_sl = position.entry_price * (1 - micro_sl)
                sl_dist = abs(position.entry_price - desired_sl) / position.entry_price
                if sl_dist < min_sl:
                    new_sl = position.entry_price * (1 - min_sl)
                else:
                    new_sl = desired_sl
            else:
                desired_sl = position.entry_price * (1 + micro_sl)
                sl_dist = abs(position.entry_price - desired_sl) / position.entry_price
                if sl_dist < min_sl:
                    new_sl = position.entry_price * (1 + min_sl)
                else:
                    new_sl = desired_sl

            if abs(position.stop_loss_price - new_sl) > 1e-8:
                position.stop_loss_price = new_sl
                changed = True

        # Persist updated position to DB when changed
        if changed:
            try:
                self.database.insert_position({
                    'id': position.order_id or None,
                    'market': position.market,
                    'side': position.side,
                    'entry_price': position.entry_price,
                    'quantity': position.quantity,
                    'stop_loss_price': position.stop_loss_price,
                    'take_profit_price': position.take_profit_price,
                    'leverage': 1.0,
                    'entry_signal': self.config.STRATEGY,
                    'notes': f"micro_applied mode={self.mode}"
                })
                logger.info(f"[MICRO] Applied micro TP/SL to {position.market}: SL={position.stop_loss_price:.2f}, TP={position.take_profit_price:.2f}")
            except Exception as e:
                logger.warning(f"Failed to persist micro-updated position for {position.market}: {e}")

        return changed

    def _apply_micro_to_all_positions(self) -> None:
        """Apply micro-mode overrides to all currently open positions."""
        open_positions = self.portfolio.get_open_positions()
        if not open_positions:
            return
        logger.info(f"[MICRO] Checking {len(open_positions)} open position(s) for micro overrides")
        for market, position in open_positions.items():
            try:
                self._apply_micro_to_position(position)
            except Exception as e:
                logger.warning(f"Error applying micro to {market}: {e}")

    def _persist_position(self, position: Position) -> None:
        """Save position to database for crash recovery"""
        try:
            import uuid
            self.database.insert_position({
                'id': position.order_id or str(uuid.uuid4()),
                'market': position.market,
                'side': position.side,
                'entry_price': position.entry_price,
                'quantity': position.quantity,
                'stop_loss_price': position.stop_loss_price,
                'take_profit_price': position.take_profit_price,
                'leverage': 1.0,
                'entry_signal': self.config.STRATEGY,
                'notes': f"mode={self.mode}"
            })
        except Exception as e:
            logger.warning(f"Could not persist position: {e}")
    
    def execute_cycle(self) -> bool:
        """Execute single trading cycle - Always fetch fresh wallet balance"""
        self.cycle_count += 1
        
        try:
            # ========== STEP 1: FETCH CURRENT WALLET BALANCE ==========
            if self.mode == 'paper':
                # Paper trading: use simulated portfolio balance
                current_equity = self.portfolio.get_total_equity()
                logger.debug(f"Cycle {self.cycle_count}: Paper mode - equity = ₹{current_equity:,.2f}")
            else:
                # Live trading: ALWAYS fetch real balance from exchange
                success, error = self.wallet_tracker.fetch_wallet_balance()
                if not success:
                    logger.error(f"Cycle {self.cycle_count}: Failed to fetch wallet balance - {error}")
                    return False
                
                current_equity = self.wallet_tracker.get_inr_balance()
                logger.info(f"Cycle {self.cycle_count}: 🔄 Wallet updated - INR balance = ₹{current_equity:,.2f}")
                
                # Log if balance changed significantly
                if abs(current_equity - self.starting_balance) > 100:
                    change = current_equity - self.starting_balance
                    logger.info(f"  📊 Balance changed: {change:+,.2f} ({change/self.starting_balance*100:+.2f}%)")
            
            self.risk_manager.update_daily_loss(current_equity)
            
            # Check daily loss limit (skip in paper mode since all cycles run in one day)
            if self.mode != 'paper' and self.risk_manager.is_daily_loss_limit_exceeded():
                logger.warning("Daily loss limit exceeded")
                return False
            
            # CHECK AND CLOSE OPEN POSITIONS BASED ON SL/TP
            self._check_open_positions()
            
            # Scan all configured pairs for trading opportunities
            for market in self.config.TRADING_PAIRS:
                # Skip if position already open for this pair
                pos = self.portfolio.get_position_for_market(market)
                if pos:
                    logger.info(f"Cycle {self.cycle_count}: {market} position open ({pos.side} @{pos.entry_price:,.2f}), monitoring SL/TP")
                    continue
                
                # Generate signal
                strategy = get_strategy(self.config.STRATEGY, self.market_data, market)
                signal_obj = strategy.generate_signal('1h')
                
                if not signal_obj:
                    logger.debug(f"Cycle {self.cycle_count}: {market} no signal")
                    continue
                
                if signal_obj.signal == Signal.HOLD:
                    logger.debug(f"Cycle {self.cycle_count}: {market} HOLD (confidence={signal_obj.confidence:.2f})")
                    continue

                # Apply micro-trade overrides if enabled (lower TP to increase trade frequency)
                if getattr(self.config, 'MICRO_TRADING_ENABLED', False):
                    micro_tp = getattr(self.config, 'MICRO_TP_PCT', None)
                    micro_sl = getattr(self.config, 'MICRO_SL_PCT', None)
                    if micro_tp is not None:
                        if signal_obj.signal == Signal.BUY:
                            signal_obj.take_profit_price = signal_obj.entry_price * (1 + micro_tp)
                        else:
                            signal_obj.take_profit_price = signal_obj.entry_price * (1 - micro_tp)
                    if micro_sl is not None:
                        min_sl = getattr(self.config, 'MIN_SL_DISTANCE', 0.01)
                        if signal_obj.signal == Signal.BUY:
                            desired_sl = signal_obj.entry_price * (1 - micro_sl)
                            sl_dist = abs(signal_obj.entry_price - desired_sl) / signal_obj.entry_price
                            if sl_dist < min_sl:
                                signal_obj.stop_loss_price = signal_obj.entry_price * (1 - min_sl)
                            else:
                                signal_obj.stop_loss_price = desired_sl
                        else:
                            desired_sl = signal_obj.entry_price * (1 + micro_sl)
                            sl_dist = abs(signal_obj.entry_price - desired_sl) / signal_obj.entry_price
                            if sl_dist < min_sl:
                                signal_obj.stop_loss_price = signal_obj.entry_price * (1 + min_sl)
                            else:
                                signal_obj.stop_loss_price = desired_sl
                    logger.info(f"  Micro-mode override applied: SL={signal_obj.stop_loss_price:.4f}, TP={signal_obj.take_profit_price:.4f}")
                
                # Spot markets: can only BUY (no short-selling)
                leverage = getattr(self.config, 'LEVERAGE', 1)
                if signal_obj.signal == Signal.SELL and leverage <= 1:
                    logger.info(f"Cycle {self.cycle_count}: {market} SELL skipped (spot, no short-selling)")
                    continue
                
                logger.info(f"Cycle {self.cycle_count}: {market} {signal_obj.signal.value} Signal")
                logger.info(f"  Entry: {signal_obj.entry_price:.2f}, SL: {signal_obj.stop_loss_price:.2f}, TP: {signal_obj.take_profit_price:.2f}")
                
                # Calculate position size
                position_size = self.risk_manager.calculate_position_size_fixed_percent(
                    current_equity,
                    signal_obj.entry_price,
                    signal_obj.stop_loss_price
                )
                
                side = 'buy' if signal_obj.signal == Signal.BUY else 'sell'
                
                # Validate
                risk_metrics = self.risk_manager.validate_order(
                    market, side, signal_obj.entry_price,
                    signal_obj.stop_loss_price, position_size,
                    current_equity, self.portfolio.balances
                )
                
                if not risk_metrics.is_safe:
                    logger.warning(f"{market} order validation failed: {risk_metrics.reason}")
                    continue
            
                # Place order
                if self.mode == 'paper':
                    logger.info(f"PAPER: {signal_obj.signal.value} {market} x{position_size:.8f} @{signal_obj.entry_price:.2f}")
                    position = Position(
                        market=market,
                        side=side,
                        quantity=position_size,
                        entry_price=signal_obj.entry_price,
                        entry_time=datetime.now(),
                        stop_loss_price=signal_obj.stop_loss_price,
                        take_profit_price=signal_obj.take_profit_price
                    )
                    self.portfolio.open_position(position)
                    self._persist_position(position)
                
                elif self.mode == 'live':
                    logger.info(f"LIVE: {signal_obj.signal.value} {market} x{position_size:.8f} @{signal_obj.entry_price:.2f}")
                    try:
                        import uuid
                        # Place limit order on CoinDCX
                        order_result, error = self.api_client.create_limit_order(
                            side=side,
                            market=market,
                            price=signal_obj.entry_price,
                            quantity=position_size,
                            client_order_id=str(uuid.uuid4())
                        )
                        
                        if error:
                            logger.error(f"❌ {market} order failed: {error}")
                            continue
                        
                        if order_result:
                            if isinstance(order_result, list) and len(order_result) > 0:
                                order_data = order_result[0]
                            else:
                                order_data = order_result
                            
                            order_id = order_data.get('id', '')
                            logger.info(f"✅ {market} order placed: {order_id}")
                            
                            position = Position(
                                market=market,
                                side=side,
                                quantity=position_size,
                                entry_price=signal_obj.entry_price,
                                entry_time=datetime.now(),
                                stop_loss_price=signal_obj.stop_loss_price,
                                take_profit_price=signal_obj.take_profit_price,
                                order_id=order_id
                            )
                            self.portfolio.open_position(position)
                            self._persist_position(position)
                        else:
                            logger.error(f"❌ {market} empty order response")
                            continue
                    except Exception as e:
                        logger.error(f"❌ {market} order error: {e}")
                        continue
            
            return True
            
        except Exception as e:
            logger.error(f"Cycle error: {e}")
            return False
    
    def _check_open_positions(self) -> None:
        """Check open positions and close if they hit SL/TP"""
        try:
            # Get all open positions
            open_positions = self.portfolio.get_open_positions()
            if not open_positions:
                logger.debug(f"[POS-MON] No open positions to monitor")
                return
            
            logger.info(f"[POS-MON] Checking {len(open_positions)} open position(s)")
            
            # Check each open position
            for market, position in open_positions.items():
                logger.debug(f"[POS-MON] Analyzing {market}: {position.side} @{position.entry_price:.2f}, SL={position.stop_loss_price:.2f}, TP={position.take_profit_price:.2f}")
                
                # Get current price for THIS market
                current_price = self.api_client.get_current_price(market)
                logger.debug(f"[POS-MON] {market}: Ticker price = {current_price}")
                
                if not current_price:
                    analysis = self.market_data.analyze_market(market, '1h')
                    if not analysis:
                        logger.warning(f"[POS-MON] {market}: Could not get price from ticker or market analysis, SKIPPING")
                        continue
                    current_price = analysis.get('price', 0)
                    logger.debug(f"[POS-MON] {market}: Using analysis price = {current_price}")
                
                if not current_price or current_price == 0:
                    logger.warning(f"[POS-MON] {market}: Invalid current price ({current_price}), SKIPPING")
                    continue
                
                # For BUY positions
                if position.side == 'buy':
                    # Hit take profit?
                    logger.debug(f"[POS-MON] {market}: BUY position - current={current_price:.2f}, TP={position.take_profit_price:.2f}")
                    if current_price >= position.take_profit_price:
                        pnl = (current_price - position.entry_price) * position.quantity
                        logger.info(f"✓ [POS-MON] {market} HIT TAKE-PROFIT @{current_price:.2f}, P&L: +{pnl:.2f}")
                        if self.mode == 'live':
                            close_result, close_err = self.api_client.create_market_order(
                                side='sell', market=market, quantity=position.quantity,
                                client_order_id=f"close_tp_{market}_{self.cycle_count}"
                            )
                            if close_err:
                                logger.error(f"✗ [POS-MON] Failed to close {market} at TP: {close_err}")
                                continue
                        self.portfolio.close_position(market, current_price, "TAKE_PROFIT")
                        self.database.close_position(market, current_price, "TAKE_PROFIT", pnl)
                        continue
                    
                    # Hit stop loss?
                    logger.debug(f"[POS-MON] {market}: BUY position - current={current_price:.2f}, SL={position.stop_loss_price:.2f}")
                    if current_price <= position.stop_loss_price:
                        pnl = (current_price - position.entry_price) * position.quantity
                        logger.warning(f"✗ [POS-MON] {market} HIT STOP-LOSS @{current_price:.2f}, P&L: {pnl:.2f}")
                        if self.mode == 'live':
                            close_result, close_err = self.api_client.create_market_order(
                                side='sell', market=market, quantity=position.quantity,
                                client_order_id=f"close_sl_{market}_{self.cycle_count}"
                            )
                            if close_err:
                                logger.error(f"✗ [POS-MON] Failed to close {market} at SL: {close_err}")
                                continue
                        self.portfolio.close_position(market, current_price, "STOP_LOSS")
                        self.database.close_position(market, current_price, "STOP_LOSS", pnl)
                        continue
                    
                    # Position still open
                    unrealized_pnl = (current_price - position.entry_price) * position.quantity
                    logger.debug(f"[POS-MON] {market}: Still open, unrealized P&L = {unrealized_pnl:.2f}")
                
                # For SELL positions
                elif position.side == 'sell':
                    # Hit take profit?
                    logger.debug(f"[POS-MON] {market}: SELL position - current={current_price:.2f}, TP={position.take_profit_price:.2f}")
                    if current_price <= position.take_profit_price:
                        pnl = (position.entry_price - current_price) * position.quantity
                        logger.info(f"✓ [POS-MON] {market} HIT TAKE-PROFIT @{current_price:.2f}, P&L: +{pnl:.2f}")
                        self.portfolio.close_position(market, current_price, "TAKE_PROFIT")
                        self.database.close_position(market, current_price, "TAKE_PROFIT", pnl)
                        continue
                    
                    # Hit stop loss?
                    logger.debug(f"[POS-MON] {market}: SELL position - current={current_price:.2f}, SL={position.stop_loss_price:.2f}")
                    if current_price >= position.stop_loss_price:
                        pnl = (position.entry_price - current_price) * position.quantity
                        logger.warning(f"✗ [POS-MON] {market} HIT STOP-LOSS @{current_price:.2f}, P&L: {pnl:.2f}")
                        self.portfolio.close_position(market, current_price, "STOP_LOSS")
                        self.database.close_position(market, current_price, "STOP_LOSS", pnl)
                        continue
        
        except Exception as e:
            logger.debug(f"Error checking positions: {e}")
    
    def shutdown(self) -> None:
        """Graceful shutdown"""
        logger.warning("Shutting down...")
        self.running = False
        
        summary = self.portfolio.get_summary()
        realized_pnl = summary['realized_pnl']
        total_pnl_pct = (summary['total_equity'] - self.starting_balance) / self.starting_balance * 100 if self.starting_balance > 0 else 0
        
        logger.info("="*70)
        logger.info(f"Final Equity: ₹{summary['total_equity']:,.2f}")
        logger.info(f"Realized P&L: ₹{realized_pnl:,.2f} ({summary['realized_pnl_percent']:.2f}%)")
        logger.info(f"Closed Trades: {summary['closed_trades']}")
        
        # Report open positions
        if summary['open_positions'] > 0:
            logger.info(f"Open Positions: {summary['open_positions']}")
            for pos_info in summary['positions']:
                logger.info(f"  {pos_info['market']}: {pos_info['side'].upper()} {pos_info['quantity']:.8f} @₹{pos_info['entry_price']:,.2f}")
        
        # Win/Loss breakdown
        if summary['closed_trades'] > 0:
            logger.info(f"Win Rate: {summary['win_rate']:.1f}%")
            logger.info(f"Profit Factor: {summary['profit_factor']:.2f}")
        
        logger.info("="*70)
    
    def run_cycles(self, num_cycles: int, interval: int = 1) -> None:
        """Run multiple cycles
        
        Args:
            num_cycles: Number of cycles to run
            interval: Seconds between cycles (default: 1)
        """
        def signal_handler(sig, frame):
            logger.warning("Signal received, shutting down...")
            self.shutdown()
            exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        
        logger.info(f"Running {num_cycles} cycles with {interval}s interval")
        
        try:
            for _ in range(num_cycles):
                if not self.running:
                    break
                self.execute_cycle()
                time.sleep(interval)
            self.shutdown()
        except KeyboardInterrupt:
            self.shutdown()
