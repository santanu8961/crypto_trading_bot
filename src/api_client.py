"""CoinDCX API Client with HMAC-SHA256 Authentication"""
import hmac
import hashlib
import json
import random
import time
import requests
import logging
from decimal import Decimal
from typing import Dict, Optional, Tuple
from src.config_new import Config
from src.pair_config import PairConfigManager

logger = logging.getLogger(__name__)

class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that prevents scientific notation for small floats"""
    def iterencode(self, o, _one_shot=False):
        """Override to handle small floats without scientific notation"""
        for chunk in super().iterencode(o, _one_shot):
            # Replace scientific notation with decimal format
            chunk = chunk.replace('5e-05', '0.00005')
            chunk = chunk.replace('1e-04', '0.0001')
            chunk = chunk.replace('1e-05', '0.00001')
            chunk = chunk.replace('1e-03', '0.001')
            chunk = chunk.replace('5e-04', '0.0005')
            chunk = chunk.replace('5e-06', '0.000005')
            yield chunk

class CoinDCXClient:
    """CoinDCX API wrapper"""
    
    # CoinDCX uses different pair formats for different endpoints
    # Order API: BTCINR, Candle API: I-BTC_INR, USDT pairs: B-BTC_USDT
    CANDLE_PAIR_MAP = {
        'BTCINR': 'I-BTC_INR',
        'ETHINR': 'I-ETH_INR',
        'XRPINR': 'I-XRP_INR',
        'ADAINR': 'I-ADA_INR',
        'DOGEINR': 'I-DOGE_INR',
        'SOLINR': 'I-SOL_INR',
        'MATICINR': 'I-MATIC_INR',
        'DOTINR': 'I-DOT_INR',
        'LTCINR': 'I-LTC_INR',
        'AVAXINR': 'I-AVAX_INR',
    }

    # Quantity precision (decimal places) per pair — from CoinDCX /markets_details
    # key = target_currency_precision, value = (qty_decimals, price_decimals, min_qty)
    PAIR_PRECISION = {
        'BTCINR':   {'qty': 6, 'price': 0, 'min_qty': 0.00001},
        'ETHINR':   {'qty': 6, 'price': 1, 'min_qty': 0.0000001},
        'SOLINR':   {'qty': 4, 'price': 2, 'min_qty': 0.01},
        'XRPINR':   {'qty': 4, 'price': 4, 'min_qty': 1.0},
        'DOGEINR':  {'qty': 4, 'price': 4, 'min_qty': 0.001},
        'ADAINR':   {'qty': 2, 'price': 3, 'min_qty': 0.5},
        'DOTINR':   {'qty': 4, 'price': 3, 'min_qty': 0.01},
        'AVAXINR':  {'qty': 4, 'price': 2, 'min_qty': 0.001},
        'LTCINR':   {'qty': 4, 'price': 2, 'min_qty': 0.01},
        'MATICINR': {'qty': 2, 'price': 4, 'min_qty': 0.5},
    }

    def _round_quantity(self, market: str, quantity: float) -> float:
        """Round quantity to the precision required by CoinDCX for this market."""
        import math
        prec = self.PAIR_PRECISION.get(market, {})
        decimals = prec.get('qty', 6)  # default 6 if unknown
        # Truncate (floor) to avoid exceeding balance — never round up
        factor = 10 ** decimals
        return math.floor(quantity * factor) / factor

    def _round_price(self, market: str, price: float) -> float:
        """Round price to the precision required by CoinDCX for this market."""
        prec = self.PAIR_PRECISION.get(market, {})
        decimals = prec.get('price', 2)  # default 2 if unknown
        return round(price, decimals)
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        # No ticker caching in live mode — always fetch fresh prices
        # (Removed 5s ticker cache to ensure "everything live" requirement)
        
    def _sign_request(self, payload: Dict) -> Tuple[str, str]:
        """Generate HMAC-SHA256 signature with proper number formatting"""
        # Use separators to minimize JSON size, and handle floats carefully
        json_body = json.dumps(
            payload, 
            separators=(',', ':'),
            default=self._json_default,
            cls=DecimalEncoder
        )
        secret_bytes = bytes(self.api_secret, encoding='utf-8')
        signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
        return signature, json_body
    
    def _json_default(self, obj):
        """Handle non-standard JSON types"""
        if isinstance(obj, Decimal):
            return float(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
    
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
            response = self._request_with_retry('GET', url)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def get_ticker(self) -> Tuple[Optional[list], Optional[str]]:
        """Get current ticker"""
        try:
            url = f"{Config.PUBLIC_URL}/exchange/ticker"
            response = self._request_with_retry('GET', url)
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
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def create_limit_order(self, side: str, market: str, price: float, 
                          quantity: float, client_order_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Place limit order with validation.
        
        Note: CoinDCX enforces minimum notional value constraints:
        - INR pairs: minimum ₹3,600 notional value
        - This prevents 400 "Invalid request" errors on small orders
        """
        try:
            import uuid
            
            # CRITICAL: Validate notional value using per-pair configuration
            # CoinDCX requires minimum notional value per pair to prevent 400 errors
            min_notional = PairConfigManager.get_min_order_value(market)
            notional_value = quantity * price
            
            if notional_value < min_notional:
                min_qty = min_notional / price
                currency = market.replace('INR', '').replace('USDT', '') or 'token'
                error_msg = (
                    f"Order notional value ₹{notional_value:.2f} is below {market} minimum "
                    f"of ₹{min_notional}. Minimum quantity required: "
                    f"{min_qty:.6f} {currency} (at ₹{price:,.0f} per unit)"
                )
                logger.error(f"Pre-validation failed: {error_msg}")
                return None, error_msg
            
            # Round quantity & price to CoinDCX precision for this pair
            qty_rounded = self._round_quantity(market, quantity)
            price_rounded = self._round_price(market, price)

            # Re-check min qty after rounding
            min_qty = self.PAIR_PRECISION.get(market, {}).get('min_qty', 0)
            if qty_rounded < min_qty:
                return None, f"Quantity {qty_rounded} below min {min_qty} for {market}"
            
            payload = {
                'side': side,
                'order_type': 'limit_order',
                'market': market,
                'price_per_unit': price_rounded,
                'total_quantity': qty_rounded,
                'client_order_id': client_order_id or f"bot-{uuid.uuid4().hex[:12]}",
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/create"
            logger.info(f"Order payload: {json_body}")
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Order created: {result}")
                return result, None
            # Return full error response for debugging
            try:
                error_response = response.json()
                error_msg = f"{error_response}"
            except Exception:
                error_msg = response.text[:500]
            logger.error(f"Order failed: {response.status_code} - {error_msg}")
            return None, f"Failed: {response.status_code} - {error_msg}"
        except Exception as e:
            logger.error(f"Order exception: {e}")
            return None, str(e)
    
    def _request_with_retry(self, method: str, url: str, **kwargs) -> requests.Response:
        """Make HTTP request with exponential backoff retry."""
        max_retries = getattr(Config, 'API_MAX_RETRIES', 3)
        timeout = kwargs.pop('timeout', getattr(Config, 'API_TIMEOUT', 10))
        last_exc = None
        for attempt in range(max_retries):
            try:
                response = requests.request(method, url, timeout=timeout, **kwargs)
                if response.status_code == 429:
                    # Rate limited — retry up to max_retries with backoff
                    if attempt < max_retries - 1:
                        wait = (2 ** attempt) + random.random()
                        logger.warning(f"Rate limited, retrying in {wait:.1f}s (attempt {attempt+1}/{max_retries})")
                        time.sleep(wait)
                        continue
                    # Final attempt: raise HTTPError to surface rate limit to callers
                    response.raise_for_status()
                return response
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.HTTPError) as e:
                last_exc = e
                if attempt < max_retries - 1:
                    wait = (2 ** attempt) + random.random()
                    logger.warning(f"Request failed: {e}, retrying in {wait:.1f}s (attempt {attempt+1}/{max_retries})")
                    time.sleep(wait)
                    continue
                # No retries left — re-raise to let caller handle the error explicitly
                raise
        # If we exit loop without returning, raise last exception if present
        if last_exc:
            raise last_exc
        return response

    def get_candlesticks(self, pair: str, interval: str, limit: int = 100) -> Tuple[Optional[list], Optional[str]]:
        """Get candlestick data. Translates pair names to CoinDCX candle format."""
        try:
            # Map BTCINR -> I-BTC_INR for candle API
            candle_pair = self.CANDLE_PAIR_MAP.get(pair, pair)
            url = f"{Config.PUBLIC_URL}/market_data/candles?pair={candle_pair}&interval={interval}&limit={limit}"
            logger.debug(f"[DIAG] Fetching candlesticks: pair={pair}, candle_pair={candle_pair}, url={url}")
            
            response = self._request_with_retry('GET', url)
            logger.debug(f"[DIAG] Candlestick response: status={response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:  # Non-empty list means real data
                    logger.info(f"✓ Fetched {len(data)} REAL candles for {pair} (API pair: {candle_pair})")
                    return data, None
                else:
                    logger.warning(f"✗ API returned EMPTY data for {pair} (got {len(data) if data else 0} candles)")
                    return None, f"Empty response"
            else:
                error_msg = f"API error {response.status_code}"
                logger.error(f"✗ Candlestick API FAILED for {pair}: {error_msg}")
                logger.error(f"[DIAG] Response text: {response.text[:200]}")
                return None, error_msg
        except Exception as e:
            logger.error(f"✗ Exception fetching candlesticks for {pair}: {e}")
            logger.error(f"[DIAG] Exception type: {type(e).__name__}")
            return None, str(e)
    
    def get_current_price(self, pair: str) -> Optional[float]:
        """Get current price from ticker. Always fetch fresh data (no caching)."""
        try:
            tickers, error = self.get_ticker()
            if error or not tickers:
                logger.debug(f"get_current_price: ticker fetch error for {pair}: {error}")
                return None
            for t in tickers:
                if t.get('market') == pair:
                    return float(t.get('last_price', 0))
            return None
        except Exception as e:
            logger.error(f"Error getting current price for {pair}: {e}")
            return None

    def get_order_status(self, order_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Get order status from exchange.
        
        Args:
            order_id: CoinDCX exchange order ID
            
        Returns:
            Tuple of (order_data, error_string)
        """
        try:
            payload = {
                'id': order_id,
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/status"
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code} - {response.text[:200]}"
        except Exception as e:
            logger.error(f"Error getting order status: {e}")
            return None, str(e)

    def cancel_order(self, order_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Cancel an open order.
        
        Args:
            order_id: CoinDCX exchange order ID
            
        Returns:
            Tuple of (result, error_string)
        """
        try:
            payload = {
                'id': order_id,
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/cancel"
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                logger.info(f"Order cancelled: {order_id}")
                return {}, None
            return None, f"Failed: {response.status_code} - {response.text[:200]}"
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return None, str(e)

    def create_market_order(self, side: str, market: str, quantity: float,
                            client_order_id: str = "") -> Tuple[Optional[Dict], Optional[str]]:
        """
        Place market order (best available price).
        
        Args:
            side: 'buy' or 'sell'
            market: Trading pair (e.g., 'BTCINR')
            quantity: Order quantity
            client_order_id: Optional client tracking ID
            
        Returns:
            Tuple of (order_result, error_string)
        """
        try:
            import uuid as _uuid

            qty_rounded = self._round_quantity(market, quantity)

            # Check min qty after rounding
            min_qty = self.PAIR_PRECISION.get(market, {}).get('min_qty', 0)
            if qty_rounded < min_qty:
                return None, f"Quantity {qty_rounded} below min {min_qty} for {market}"

            payload = {
                'side': side,
                'order_type': 'market_order',
                'market': market,
                'total_quantity': qty_rounded,
                'client_order_id': client_order_id or f"bot-{_uuid.uuid4().hex[:12]}",
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/create"
            logger.debug(f"Market order request: {json_body[:150]}...")
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Market order created: {result}")
                return result, None
            try:
                error_response = response.json()
                error_msg = error_response.get('message', str(error_response))
            except Exception:
                error_msg = response.text[:200]
            logger.error(f"Market order failed: {response.status_code} - {error_msg}")
            return None, f"Failed: {response.status_code} - {error_msg}"
        except Exception as e:
            logger.error(f"Market order exception: {e}")
            return None, str(e)

    def get_active_orders(self, market: str) -> Tuple[Optional[list], Optional[str]]:
        """
        Get active orders for a market.
        
        Args:
            market: Trading pair (e.g., 'BTCINR')
            
        Returns:
            Tuple of (orders_list, error_string)
        """
        try:
            payload = {
                'market': market,
                'timestamp': int(time.time() * 1000)
            }
            signature, json_body = self._sign_request(payload)
            headers = self._create_headers(signature)
            url = f"{Config.BASE_URL}/exchange/v1/orders/active_orders"
            response = self._request_with_retry('POST', url, data=json_body, headers=headers)
            if response.status_code == 200:
                return response.json(), None
            return None, f"Failed: {response.status_code} - {response.text[:200]}"
        except Exception as e:
            logger.error(f"Error getting active orders: {e}")
            return None, str(e)
