"""Database models and schema for trading bot"""
import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager for trading bot"""
    
    def __init__(self, db_path: str = "data/trading_bot.db"):
        self.db_path = db_path
        self.init_schema()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_schema(self):
        """Initialize database schema"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Orders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                client_order_id TEXT UNIQUE,
                market TEXT NOT NULL,
                side TEXT NOT NULL,
                order_type TEXT NOT NULL,
                price_per_unit REAL,
                total_quantity REAL NOT NULL,
                filled_quantity REAL DEFAULT 0,
                remaining_quantity REAL DEFAULT 0,
                status TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                filled_at TIMESTAMP
            )
        """)
        
        # Trades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id TEXT PRIMARY KEY,
                order_id TEXT,
                market TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity REAL NOT NULL,
                price REAL NOT NULL,
                fee REAL DEFAULT 0,
                fee_currency TEXT,
                pnl REAL DEFAULT 0,
                pnl_percent REAL DEFAULT 0,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                entry_signal TEXT,
                exit_signal TEXT,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            )
        """)
        
        # Positions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id TEXT PRIMARY KEY,
                market TEXT NOT NULL UNIQUE,
                side TEXT NOT NULL,
                entry_price REAL NOT NULL,
                quantity REAL NOT NULL,
                stop_loss_price REAL NOT NULL,
                take_profit_price REAL NOT NULL,
                liquidation_price REAL,
                margin_used REAL DEFAULT 0,
                leverage REAL DEFAULT 1.0,
                entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'open',
                entry_signal TEXT,
                notes TEXT
            )
        """)
        
        # Performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL UNIQUE,
                starting_balance REAL NOT NULL,
                ending_balance REAL NOT NULL,
                daily_pnl REAL,
                daily_pnl_percent REAL,
                trades_count INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                win_rate REAL,
                max_drawdown REAL,
                sharpe_ratio REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Signals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                market TEXT NOT NULL,
                strategy TEXT NOT NULL,
                signal TEXT NOT NULL,
                confidence REAL,
                indicators TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Balance history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS balance_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency TEXT NOT NULL,
                balance REAL NOT NULL,
                locked_balance REAL DEFAULT 0,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Database schema initialized at {self.db_path}")
    
    def insert_order(self, order_data: Dict[str, Any]) -> bool:
        """Insert order record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO orders (
                    id, client_order_id, market, side, order_type,
                    price_per_unit, total_quantity, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order_data.get('id'),
                order_data.get('client_order_id'),
                order_data.get('market'),
                order_data.get('side'),
                order_data.get('order_type'),
                order_data.get('price_per_unit'),
                order_data.get('total_quantity'),
                order_data.get('status', 'pending')
            ))
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error inserting order: {e}")
            return False
        finally:
            conn.close()
    
    def update_order_status(self, order_id: str, status: str, filled_qty: float = None) -> bool:
        """Update order status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if filled_qty is not None:
                cursor.execute("""
                    UPDATE orders 
                    SET status = ?, filled_quantity = ?, 
                        remaining_quantity = total_quantity - ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status, filled_qty, filled_qty, order_id))
            else:
                cursor.execute("""
                    UPDATE orders 
                    SET status = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status, order_id))
            
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error updating order: {e}")
            return False
        finally:
            conn.close()
    
    def insert_trade(self, trade_data: Dict[str, Any]) -> bool:
        """Insert executed trade record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO trades (
                    id, order_id, market, side, quantity, price,
                    fee, fee_currency, entry_signal, exit_signal
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trade_data.get('id'),
                trade_data.get('order_id'),
                trade_data.get('market'),
                trade_data.get('side'),
                trade_data.get('quantity'),
                trade_data.get('price'),
                trade_data.get('fee', 0),
                trade_data.get('fee_currency'),
                trade_data.get('entry_signal'),
                trade_data.get('exit_signal')
            ))
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error inserting trade: {e}")
            return False
        finally:
            conn.close()
    
    def insert_position(self, position_data: Dict[str, Any]) -> bool:
        """Insert or replace position record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO positions (
                    id, market, side, entry_price, quantity,
                    stop_loss_price, take_profit_price, leverage, entry_signal, notes,
                    status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open')
            """, (
                position_data.get('id'),
                position_data.get('market'),
                position_data.get('side'),
                position_data.get('entry_price'),
                position_data.get('quantity'),
                position_data.get('stop_loss_price'),
                position_data.get('take_profit_price'),
                position_data.get('leverage', 1.0),
                position_data.get('entry_signal'),
                position_data.get('notes')
            ))
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error inserting position: {e}")
            return False
        finally:
            conn.close()

    def close_position(self, market: str, exit_price: float, exit_signal: str, pnl: float) -> bool:
        """Mark position as closed"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE positions 
                SET status = 'closed', notes = ?, updated_at = CURRENT_TIMESTAMP
                WHERE market = ? AND status = 'open'
            """, (f"exit@{exit_price:.2f} {exit_signal} pnl={pnl:.2f}", market))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error closing position in DB: {e}")
            return False
        finally:
            conn.close()
    
    def insert_signal(self, signal_data: Dict[str, Any]) -> bool:
        """Insert generated signal record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO signals (market, strategy, signal, confidence, indicators)
                VALUES (?, ?, ?, ?, ?)
            """, (
                signal_data.get('market'),
                signal_data.get('strategy'),
                signal_data.get('signal'),
                signal_data.get('confidence'),
                signal_data.get('indicators')
            ))
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error inserting signal: {e}")
            return False
        finally:
            conn.close()
    
    def get_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM positions WHERE status = 'open'")
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_order_history(self, limit: int = 100) -> List[Dict]:
        """Get recent order history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM orders 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_daily_performance(self, date: str) -> Optional[Dict]:
        """Get daily performance metrics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM performance WHERE date = ?", (date,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
