"""
Binance Futures Testnet Client
"""
import logging
from typing import Dict, Any, Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests
from requests.exceptions import RequestException
from datetime import datetime

logger = logging.getLogger(__name__)

class BinanceFuturesClient:
    """
    Wrapper for Binance Futures Testnet API
    """
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize the Binance Futures client
        
        Args:
            api_key: Binance Futures Testnet API key
            api_secret: Binance Futures Testnet API secret
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.client = None
        self._initialize_client()
        
    def _initialize_client(self):
        """Initialize the Binance client with futures testnet configuration"""
        try:
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True
            )
            # Switch to futures testnet
            self.client.futures_account()
            logger.info("Binance Futures Testnet client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {e}")
            raise
            
    def get_server_time(self) -> int:
        """
        Get server time from Binance
        
        Returns:
            int: Server time in milliseconds
        """
        try:
            response = self.client.futures_time()
            server_time = response['serverTime']
            logger.debug(f"Server time: {server_time}")
            return server_time
        except Exception as e:
            logger.error(f"Failed to get server time: {e}")
            raise
            
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get futures account information
        
        Returns:
            Dict: Account information
        """
        try:
            account_info = self.client.futures_account()
            logger.debug("Account info retrieved successfully")
            return account_info
        except BinanceAPIException as e:
            logger.error(f"Binance API error getting account info: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting account info: {e}")
            raise
            
    def get_symbol_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get symbol information
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            
        Returns:
            Dict: Symbol information
        """
        try:
            exchange_info = self.client.futures_exchange_info()
            symbol_info = None
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol:
                    symbol_info = s
                    break
                    
            if not symbol_info:
                raise ValueError(f"Symbol {symbol} not found")
                
            logger.debug(f"Symbol info retrieved for {symbol}")
            return symbol_info
        except BinanceAPIException as e:
            logger.error(f"Binance API error getting symbol info: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting symbol info: {e}")
            raise
            
    def place_order(self, 
                   symbol: str,
                   side: str,
                   order_type: str,
                   quantity: float,
                   price: Optional[float] = None,
                   reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place an order on Binance Futures
        
        Args:
            symbol: Trading pair symbol
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price for LIMIT orders
            reduce_only: Whether order is reduce-only
            
        Returns:
            Dict: Order response
        """
        try:
            # Convert to uppercase for API
            side = side.upper()
            order_type = order_type.upper()
            
            # Prepare order parameters
            order_params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': quantity,
                'reduceOnly': reduce_only
            }
            
            # Add price for limit orders
            if order_type == 'LIMIT':
                if price is None:
                    raise ValueError("Price is required for LIMIT orders")
                order_params['price'] = price
                order_params['timeInForce'] = 'GTC'  # Good Till Cancel
            
            # Log order request
            logger.info(f"Placing order: {order_params}")
            
            # Place order
            if order_type == 'MARKET':
                order_response = self.client.futures_create_order(**order_params)
            else:  # LIMIT
                order_response = self.client.futures_create_order(**order_params)
            
            # Log order response
            logger.info(f"Order placed successfully: {order_response.get('orderId')}")
            logger.debug(f"Order details: {order_response}")
            
            return order_response
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error placing order: {e}")
            raise
        except BinanceRequestException as e:
            logger.error(f"Binance request error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing order: {e}")
            raise
            
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order status
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Dict: Order status
        """
        try:
            order_status = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.debug(f"Order {order_id} status retrieved")
            return order_status
        except Exception as e:
            logger.error(f"Failed to get order status: {e}")
            raise