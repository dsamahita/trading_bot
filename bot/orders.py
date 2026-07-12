"""
Order placement logic
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from .client import BinanceFuturesClient
from .validators import validate_order_params

logger = logging.getLogger(__name__)

class OrderManager:
    """
    Manages order placement and tracking
    """
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize OrderManager
        
        Args:
            client: BinanceFuturesClient instance
        """
        self.client = client
        self.order_history = []
        logger.info("OrderManager initialized")
        
    def place_order(self,
                   symbol: str,
                   side: str,
                   order_type: str,
                   quantity: float,
                   price: Optional[float] = None,
                   reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place an order with validation
        
        Args:
            symbol: Trading pair symbol
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Order price (required for LIMIT)
            reduce_only: Whether order is reduce-only
            
        Returns:
            Dict: Order response with additional metadata
        """
        # Validate parameters
        is_valid, error_msg = validate_order_params(
            symbol, side, order_type, quantity, price
        )
        
        if not is_valid:
            raise ValueError(f"Invalid order parameters: {error_msg}")
        
        # Get symbol info for validation
        try:
            symbol_info = self.client.get_symbol_info(symbol)
            # Could add additional validation like minQty, step size, etc.
            logger.debug(f"Symbol info retrieved: {symbol_info['symbol']}")
        except Exception as e:
            logger.warning(f"Could not retrieve symbol info: {e}")
            # Continue anyway - API will reject if invalid
        
        # Place the order
        try:
            order_response = self.client.place_order(
                symbol=symbol.upper(),
                side=side.upper(),
                order_type=order_type.upper(),
                quantity=quantity,
                price=price,
                reduce_only=reduce_only
            )
            
            # Add metadata to response
            order_response['_timestamp'] = datetime.now().isoformat()
            order_response['_request_summary'] = {
                'symbol': symbol,
                'side': side,
                'order_type': order_type,
                'quantity': quantity,
                'price': price
            }
            
            # Store in history
            self.order_history.append(order_response)
            
            return order_response
            
        except Exception as e:
            logger.error(f"Order placement failed: {e}")
            raise
            
    def get_order_summary(self, order_response: Dict[str, Any]) -> str:
        """
        Generate a human-readable order summary
        
        Args:
            order_response: Order response from API
            
        Returns:
            str: Order summary
        """
        summary = []
        summary.append("=" * 50)
        summary.append("ORDER SUMMARY")
        summary.append("=" * 50)
        
        # Request summary
        if '_request_summary' in order_response:
            req = order_response['_request_summary']
            summary.append(f"Symbol:       {req.get('symbol', 'N/A')}")
            summary.append(f"Side:         {req.get('side', 'N/A')}")
            summary.append(f"Type:         {req.get('order_type', 'N/A')}")
            summary.append(f"Quantity:     {req.get('quantity', 'N/A')}")
            summary.append(f"Price:        {req.get('price', 'MARKET') if req.get('price') else 'MARKET'}")
        
        # Response details
        summary.append("-" * 50)
        summary.append(f"Order ID:     {order_response.get('orderId', 'N/A')}")
        summary.append(f"Client ID:    {order_response.get('clientOrderId', 'N/A')}")
        summary.append(f"Status:       {order_response.get('status', 'N/A')}")
        summary.append(f"Executed Qty: {order_response.get('executedQty', 'N/A')}")
        summary.append(f"Avg Price:    {order_response.get('avgPrice', 'N/A')}")
        
        if 'price' in order_response and order_response.get('price'):
            summary.append(f"Order Price:  {order_response.get('price', 'N/A')}")
        
        if 'cummulativeQuoteQty' in order_response:
            summary.append(f"Total Value:  {order_response.get('cummulativeQuoteQty', 'N/A')}")
        
        if '_timestamp' in order_response:
            summary.append(f"Timestamp:    {order_response.get('_timestamp', 'N/A')}")
        
        summary.append("=" * 50)
        
        return "\n".join(summary)
        
    def print_order_summary(self, order_response: Dict[str, Any]):
        """
        Print order summary to console
        
        Args:
            order_response: Order response from API
        """
        print(self.get_order_summary(order_response))
        
    def get_order_history(self) -> list:
        """
        Get order history
        
        Returns:
            list: List of orders
        """
        return self.order_history