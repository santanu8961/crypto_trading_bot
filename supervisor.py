#!/usr/bin/env python3
"""
Bot Supervisor - Keeps Trading Bot Running Continuously

Auto-restart on failure, monitors wallet, prevents duplicate instances,
logs all activity, and provides real-time status updates.
"""

import subprocess
import time
import sys
import os
import logging
import signal
import psutil
from pathlib import Path
from datetime import datetime

# Setup logging
log_dir = Path(__file__).parent / 'logs'
log_dir.mkdir(exist_ok=True)
log_file = log_dir / 'bot_supervisor.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BotSupervisor:
    """Supervises trading bot process, auto-restarts on failure"""
    
    def __init__(self, pairs='ETHINR,XRPINR,SOLINR', strategy='ema', 
                 log_level='INFO', interval=60):
        self.pairs = pairs
        self.strategy = strategy
        self.log_level = log_level
        self.interval = interval
        self.process = None
        self.running = True
        self.start_time = None
        self.restart_count = 0
        self.max_consecutive_failures = 5
        self.consecutive_failures = 0
        # Heartbeat timeout for detecting hung-but-alive bot processes (seconds)
        # Default: 3x interval or at least 120s
        self.heartbeat_timeout = max(120, self.interval * 3)
        
        # Signal handlers
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        
        logger.info("=" * 80)
        logger.info("🤖 BOT SUPERVISOR INITIALIZED")
        logger.info("=" * 80)
        logger.info(f"Trading Pairs: {self.pairs}")
        logger.info(f"Strategy: {self.strategy}")
        logger.info(f"Check Interval: {self.interval}s")
        logger.info(f"Log Level: {self.log_level}")
    
    def _handle_shutdown(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        logger.warning("\n\n🛑 Shutdown signal received, terminating bot...")
        self.running = False
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Force killing bot process...")
                self.process.kill()
        sys.exit(0)
    
    def _check_other_instances(self):
        """Check if another bot instance is already running"""
        current_pid = os.getpid()
        
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                # Skip self
                if proc.pid == current_pid:
                    continue
                
                # Check if this is a bot process
                cmdline = ' '.join(proc.cmdline() if proc.cmdline() else [])
                if 'main.py' in cmdline and '--mode=live' in cmdline:
                    logger.warning(f"⚠️  Found another bot instance (PID: {proc.pid})")
                    logger.warning(f"   Command: {cmdline}")
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return False
    
    def _get_bot_command(self):
        """Build the bot startup command"""
        cmd = [
            sys.executable, 'main.py',
            '--mode=live',
            f'--pairs={self.pairs}',
            f'--strategy={self.strategy}',
            f'--interval={self.interval}',
            f'--loglevel={self.log_level}',
            '--cycles=999999',  # Run indefinitely
            '--skip-confirm'  # Auto-confirm prompts in supervisor mode
        ]
        return cmd
    
    def _start_bot(self):
        """Start the trading bot process"""
        logger.info("\n🚀 Starting trading bot...")
        
        cmd = self._get_bot_command()
        logger.debug(f"Command: {' '.join(cmd)}")
        
        try:
            self.process = subprocess.Popen(
                cmd,
                cwd=Path(__file__).parent,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            self.start_time = time.time()
            self.restart_count += 1
            self.consecutive_failures = 0
            
            logger.info(f"✅ Bot started (PID: {self.process.pid})")
            logger.info(f"📊 Restart count: {self.restart_count}")
            
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start bot: {e}")
            return False
    
    def _monitor_bot(self):
        """Monitor bot health and auto-restart if needed"""
        while self.running:
            try:
                # Check if bot is still running
                if self.process is None:
                    logger.warning("⚠️  Bot process is None, will restart...")
                    if not self._start_bot():
                        self.consecutive_failures += 1
                        time.sleep(5)
                        continue
                
                poll_result = self.process.poll()
                
                if poll_result is not None:
                    # Bot exited
                    runtime = time.time() - self.start_time
                    logger.warning(f"⚠️  Bot exited with code {poll_result} (uptime: {runtime:.1f}s)")
                    
                    # Read remaining output
                    if self.process.stdout:
                        try:
                            _, stderr = self.process.communicate(timeout=1)
                            if stderr:
                                logger.error(f"Bot stderr:\n{stderr[-500:]}")
                        except:
                            pass
                    
                    self.consecutive_failures += 1
                    
                    if self.consecutive_failures >= self.max_consecutive_failures:
                        logger.error(f"❌ Bot failed {self.max_consecutive_failures} times consecutively!")
                        logger.error("💡 Possible causes:")
                        logger.error("   1. Wallet balance insufficient for trading")
                        logger.error("   2. API connection issues")
                        logger.error("   3. Configuration error")
                        logger.error("   4. Network connectivity problems")
                        logger.error("\n✋ STOPPING SUPERVISOR - Please check logs and fix issues")
                        self.running = False
                        break
                    
                    # Wait before restart (exponential backoff)
                    wait_time = min(30, 5 * self.consecutive_failures)
                    logger.warning(f"⏳ Waiting {wait_time}s before restart...")
                    time.sleep(wait_time)
                    
                    if not self._start_bot():
                        time.sleep(5)
                else:
                    # Bot is running, check for hung-but-alive state via log heartbeat
                    try:
                        if self._is_bot_unresponsive():
                            logger.error("⚠️  Bot process appears unresponsive (no log updates). Restarting...")
                            # Attempt graceful shutdown then force-kill
                            try:
                                self.process.terminate()
                                self.process.wait(timeout=10)
                            except subprocess.TimeoutExpired:
                                logger.warning("Force killing bot process due to no response...")
                                try:
                                    self.process.kill()
                                except Exception:
                                    pass

                            # Collect any remaining output for debugging
                            try:
                                out, err = self.process.communicate(timeout=1)
                                if err:
                                    logger.error(f"Bot stderr (truncated): {err[-1000:]}")
                            except Exception:
                                pass

                            # Clear process and restart
                            self.process = None
                            logger.info("⏳ Restarting bot after detecting unresponsive state...")
                            time.sleep(2)
                            if not self._start_bot():
                                self.consecutive_failures += 1
                                time.sleep(5)
                                continue

                    except Exception as hb_err:
                        logger.debug(f"Heartbeat check failed: {hb_err}")

                    # Bot is running, reset failure counter
                    if self.consecutive_failures > 0:
                        logger.info("✅ Bot is running stable")
                        self.consecutive_failures = 0
                
                # Check status every interval
                time.sleep(self.interval)
            
            except KeyboardInterrupt:
                logger.warning("\n🛑 Supervisor interrupted by user")
                self.running = False
                break
            except Exception as e:
                logger.error(f"❌ Monitor error: {e}")
                time.sleep(5)

    def _is_bot_unresponsive(self) -> bool:
        """Determine if bot is hung by checking trading log modification time.

        Returns True when the trading log has not been updated within heartbeat_timeout.
        """
        try:
            trading_log = Path(__file__).parent / 'logs' / 'trading_bot.log'
            if not trading_log.exists():
                return False
            last_mod = trading_log.stat().st_mtime
            age = time.time() - last_mod
            if age > self.heartbeat_timeout:
                logger.warning(f"Bot log last modified {age:.0f}s ago (> {self.heartbeat_timeout}s)")
                return True
            return False
        except Exception as e:
            logger.error(f"Error checking bot heartbeat: {e}")
            return False
    
    def run(self):
        """Main supervisor loop"""
        try:
            # Check for other instances
            if self._check_other_instances():
                logger.warning("❌ Another bot instance is running. Please stop it first.")
                return 1
            
            # Start the bot
            if not self._start_bot():
                return 1
            
            # Monitor the bot
            self._monitor_bot()
            
            # Cleanup
            if self.process:
                self.process.terminate()
                try:
                    self.process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            
            logger.info("\n" + "=" * 80)
            logger.info("🛑 Bot supervisor stopped")
            logger.info(f"📊 Total restarts: {self.restart_count}")
            logger.info("=" * 80)
            
            return 0
        
        except Exception as e:
            logger.error(f"❌ Fatal supervisor error: {e}", exc_info=True)
            return 1


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Bot Supervisor - Keeps trading bot running with auto-restart'
    )
    parser.add_argument('--pairs', default='ETHINR,XRPINR,SOLINR',
                       help='Trading pairs (default: ETHINR,XRPINR,SOLINR)')
    parser.add_argument('--strategy', default='ema',
                       help='Trading strategy (default: ema)')
    parser.add_argument('--interval', type=int, default=60,
                       help='Health check interval in seconds (default: 60)')
    parser.add_argument('--loglevel', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Log level (default: INFO)')
    
    args = parser.parse_args()
    
    supervisor = BotSupervisor(
        pairs=args.pairs,
        strategy=args.strategy,
        log_level=args.loglevel,
        interval=args.interval
    )
    
    return supervisor.run()


if __name__ == '__main__':
    sys.exit(main())
