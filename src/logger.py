"""Professional logging system with file rotation and structured logging"""
import logging
import logging.handlers
import json
from datetime import datetime
from pathlib import Path
from typing import Optional


class JsonFormatter(logging.Formatter):
    """Format logs as JSON for aggregation"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_obj = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
            'message': record.getMessage(),
            'context': {}
        }
        
        # Add extra context if provided
        if hasattr(record, 'order_id'):
            log_obj['context']['order_id'] = record.order_id
        if hasattr(record, 'market'):
            log_obj['context']['market'] = record.market
        if hasattr(record, 'strategy'):
            log_obj['context']['strategy'] = record.strategy
        if hasattr(record, 'cycle_count'):
            log_obj['context']['cycle_count'] = record.cycle_count
        
        # Add exception info if present
        if record.exc_info:
            log_obj['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': self.formatException(record.exc_info)
            }
        
        return json.dumps(log_obj)


class ColoredFormatter(logging.Formatter):
    """Colored console formatter"""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f'{color}{record.levelname}{self.RESET}'
        
        format_str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        formatter = logging.Formatter(format_str)
        return formatter.format(record)


def setup_logging(
    name: str = 'trading_bot',
    log_level: str = 'INFO',
    log_dir: str = 'logs',
    console_level: str = None,
    file_level: str = 'DEBUG'
) -> logging.Logger:
    """Setup comprehensive logging system"""
    
    # Console level defaults to log_level if not specified
    if console_level is None:
        console_level = log_level
    
    # Create log directory
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # Get logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers
    logger.handlers = []
    
    # Console handler (colorized, follows log_level)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, console_level))
    console_handler.setFormatter(ColoredFormatter())
    logger.addHandler(console_handler)
    
    # Main log file with rotation (all levels)
    main_log = log_path / 'trading_bot.log'
    main_file_handler = logging.handlers.RotatingFileHandler(
        main_log,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=20,
        encoding='utf-8'
    )
    main_file_handler.setLevel(logging.DEBUG)
    main_file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    ))
    logger.addHandler(main_file_handler)
    
    # Orders log file
    orders_log = log_path / 'orders.log'
    orders_handler = logging.handlers.RotatingFileHandler(
        orders_log,
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    orders_handler.setLevel(logging.INFO)
    orders_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))
    orders_logger = logging.getLogger(f'{name}.orders')
    orders_logger.addHandler(orders_handler)
    
    # Trades log file
    trades_log = log_path / 'trades.log'
    trades_handler = logging.handlers.RotatingFileHandler(
        trades_log,
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    trades_handler.setLevel(logging.INFO)
    trades_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))
    trades_logger = logging.getLogger(f'{name}.trades')
    trades_logger.addHandler(trades_handler)
    
    # Errors log file
    errors_log = log_path / 'errors.log'
    errors_handler = logging.handlers.RotatingFileHandler(
        errors_log,
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    errors_handler.setLevel(logging.WARNING)
    errors_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    ))
    logger.addHandler(errors_handler)
    
    # Performance log file
    perf_log = log_path / 'performance.log'
    perf_handler = logging.handlers.RotatingFileHandler(
        perf_log,
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    perf_handler.setLevel(logging.INFO)
    perf_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(message)s'
    ))
    perf_logger = logging.getLogger(f'{name}.performance')
    perf_logger.addHandler(perf_handler)
    
    logger.info(f"Logging initialized - Level: {log_level}, Directory: {log_dir}")
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


def log_order(msg: str, **context):
    """Log order event with context"""
    logger = get_logger('trading_bot.orders')
    record = logging.LogRecord(
        name='trading_bot.orders',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg=msg,
        args=(),
        exc_info=None
    )
    for key, value in context.items():
        setattr(record, key, value)
    logger.handle(record)


def log_trade(msg: str, **context):
    """Log trade event with context"""
    logger = get_logger('trading_bot.trades')
    record = logging.LogRecord(
        name='trading_bot.trades',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg=msg,
        args=(),
        exc_info=None
    )
    for key, value in context.items():
        setattr(record, key, value)
    logger.handle(record)


def log_performance(msg: str):
    """Log performance metrics"""
    logger = get_logger('trading_bot.performance')
    logger.info(msg)
