"""WebSocket Handler - Real-time Market Feeds

Maintains persistent connection to CoinDCX WebSocket for real-time updates.
Implements auto-reconnect with exponential backoff.
"""

import logging
import threading
import time
import json
from typing import Callable, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class WebSocketHandler:
    """
    WebSocket connection manager for real-time feeds.
    
    Handles:
    - Connection management
    - Heartbeat/ping-pong
    - Auto-reconnect with backoff
    - Event subscription/unsubscription
    - Message queuing
    """
    
    WS_URL = "wss://stream.coindcx.com/market_data"
    HEARTBEAT_INTERVAL = 25  # seconds
    MAX_RECONNECT_WAIT = 60  # seconds
    
    def __init__(self):
        self.connected = False
        self.ws_connection = None
        self.subscriptions: Dict[str, Callable] = {}
        self.message_queue = []
        self.reconnect_attempt = 0
        
        logger.info("WebSocketHandler initialized")
    
    def connect(self) -> bool:
        """
        Establish WebSocket connection.
        
        Returns:
            True if connected successfully
        """
        try:
            logger.info(f"Connecting to {self.WS_URL}")
            
            # Placeholder: In production, use websocket-client library
            # import websocket
            # self.ws_connection = websocket.create_connection(self.WS_URL)
            
            self.connected = True
            self.reconnect_attempt = 0
            logger.info("WebSocket connected")
            
            # Start heartbeat thread
            self._start_heartbeat()
            
            return True
            
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return False
    
    def disconnect(self) -> None:
        """Close WebSocket connection"""
        try:
            if self.ws_connection:
                self.ws_connection.close()
            self.connected = False
            logger.info("WebSocket disconnected")
        except Exception as e:
            logger.error(f"Disconnect error: {e}")
    
    def subscribe(self, channel: str, callback: Callable) -> None:
        """
        Subscribe to a WebSocket channel.
        
        Args:
            channel: Channel name (e.g., 'order-updates', 'price-BTCUSD')
            callback: Function to call when message received
        """
        self.subscriptions[channel] = callback
        logger.info(f"Subscribed to {channel}")
        
        # Send subscription message
        self._send_subscription(channel)
    
    def unsubscribe(self, channel: str) -> None:
        """Unsubscribe from channel"""
        if channel in self.subscriptions:
            del self.subscriptions[channel]
            logger.info(f"Unsubscribed from {channel}")
    
    def _send_subscription(self, channel: str) -> None:
        """Send subscription message"""
        try:
            msg = {
                'action': 'subscribe',
                'channel': channel,
                'timestamp': int(datetime.now().timestamp() * 1000)
            }
            
            if self.ws_connection:
                self.ws_connection.send(json.dumps(msg))
                logger.debug(f"Subscription sent for {channel}")
        except Exception as e:
            logger.error(f"Subscription error: {e}")
    
    def _start_heartbeat(self) -> None:
        """Start heartbeat thread"""
        def heartbeat():
            while self.connected:
                try:
                    if self.ws_connection:
                        self.ws_connection.ping()
                    time.sleep(self.HEARTBEAT_INTERVAL)
                except Exception as e:
                    logger.warning(f"Heartbeat error: {e}")
                    self._handle_disconnect()
        
        heartbeat_thread = threading.Thread(target=heartbeat, daemon=True)
        heartbeat_thread.start()
        logger.debug("Heartbeat thread started")
    
    def _handle_disconnect(self) -> None:
        """Handle connection loss and attempt reconnect"""
        self.connected = False
        self.reconnect_attempt += 1
        
        # Exponential backoff
        wait_time = min(2 ** self.reconnect_attempt, self.MAX_RECONNECT_WAIT)
        
        logger.warning(f"Connection lost. Reconnecting in {wait_time}s (attempt {self.reconnect_attempt})")
        time.sleep(wait_time)
        
        # Attempt reconnect
        if self.connect():
            # Re-subscribe to all channels
            for channel in self.subscriptions.keys():
                self._send_subscription(channel)
    
    def on_message(self, message: str) -> None:
        """
        Handle incoming WebSocket message.
        
        Routes to appropriate subscription handler.
        """
        try:
            data = json.loads(message)
            channel = data.get('channel', '')
            
            if channel in self.subscriptions:
                callback = self.subscriptions[channel]
                callback(data)
            else:
                logger.debug(f"Message from unknown channel: {channel}")
        
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON received: {message}")
        except Exception as e:
            logger.error(f"Message handling error: {e}")
    
    def get_queue(self) -> list:
        """Get and clear message queue"""
        queue = self.message_queue.copy()
        self.message_queue.clear()
        return queue
    
    def is_connected(self) -> bool:
        """Check connection status"""
        return self.connected
