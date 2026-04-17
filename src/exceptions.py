"""Custom exception hierarchy for trading bot"""


class TradingBotException(Exception):
    """Base exception for all trading bot errors"""
    pass


class ConfigurationError(TradingBotException):
    """Configuration-related errors"""
    pass


class ApiAuthenticationError(TradingBotException):
    """API authentication failures"""
    pass


class ApiRequestError(TradingBotException):
    """API request failures"""
    pass


class RateLimitError(TradingBotException):
    """Rate limit exceeded"""
    pass


class InsufficientFundsError(TradingBotException):
    """Insufficient account balance for order"""
    pass


class InvalidOrderError(TradingBotException):
    """Invalid order parameters"""
    pass


class OrderExecutionError(TradingBotException):
    """Order execution failures"""
    pass


class MarginError(TradingBotException):
    """Margin-related errors"""
    pass


class LiquidationError(TradingBotException):
    """Liquidation-related errors"""
    pass


class PositioningError(TradingBotException):
    """Position management errors"""
    pass


class StrategyError(TradingBotException):
    """Strategy execution errors"""
    pass


class DatabaseError(TradingBotException):
    """Database operation errors"""
    pass


class WebSocketError(TradingBotException):
    """WebSocket connection errors"""
    pass
