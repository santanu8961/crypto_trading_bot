"""CoinDCX API Client with HMAC-SHA256 Authentication"""
import hmac
import hashlib
import json
import time
import requests
import logging
from typing import Dict, Optional, Tuple
from src.config import Config

logger = logging.getLogger(__name__)

class CoinDCXClient:
    """CoinDCX API wrapper"""
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        
    def _sign_request(self, payload: Dict) -> Tuple[str, str]:
        """Generate HMAC-SHA256 signature"""
        json_body = json.dumps(payload, separators=(',', ':'))
        secret_bytes = bytes(self.api_secret, encoding='utf-8')
        signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
        return signature, json_body
    
    def _create_headers(self, signature: str) -> Dict:
        """Create authenticated request headers"""
        return {
            'Content-Type': 'application/json',
            'X-AUTH-APIKEY': self.api_key,
            'X-AUTH-SIGNATURE': signature
        }
    
    def get_markets(self) -> Tuple[Optional[list], Optional[str]]:
        """Get all active market pairs"""
        try:
            url = f"{Config.PUBLIC_URL}/exchange/v1/markets"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def get_ticker(self) -> Tuple[Optional[list], Optional[str]]:
        """Get current ticker"""
        try:
            url = f"{Config.PUBLIC_URL}/exchange/ticker"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def get_balances(self) -> Tuple[Optional[list], Optional[str]]:
        """Get account balances"""
        try:
            payload = {'timestamp': int(time.time() * 1000)}
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/users/balances"
            response = requests.post(url, data=json_body, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def create_limit_order(self, side: str, market: str, price: float, 
                          quantity: float, client_order_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """Place limit order"""
        try:
            import uuid
            payload = {
                'side': side,
                'order_type': 'limit_order',
                'market': market,
                'price_per_unit': price,
                'total_quantity': quantity,
                'client_order_id': client_order_id or f"bot-{uuid.uuid4().hex[:12]}",
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/create"
            response = requests.post(url, data=json_body, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def get_candlesticks(self, pair: str, interval: str, limit: int = 100) -> Tuple[Optional[list], Optional[str]]:
        """Get candlestick data"""
        try:
            url = f"{Config.PUBLIC_URL}/market_data/candles?pair={pair}&interval={interval}&limit={limit}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
