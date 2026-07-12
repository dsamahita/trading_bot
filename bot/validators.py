"""
Input validation for trading bot
"""
import logging
from typing import Tuple, Optional
import re

logger = logging.getLogger(__name__)

def validate_symbol(symbol: str) -> bool:
    """
    Validate trading symbol format
    
    Args:
        symbol: Trading pair symbol
        
    Returns:
        bool: True if valid
    """
    # Basic validation - should be uppercase alphanumeric with optional slash
    pattern = r'^[A-Z0-9/]+$'
    if not re.match(pattern, symbol):
        logger.error(f"Invalid symbol format: {symbol}")
        return False
    return True

def validate_side(side: str) -> bool:
    """
    Validate order side
    
    Args:
        side: BUY or SELL
        
    Returns:
        bool: True if valid
    """
    side = side.upper()
    if side not in ['BUY', 'SELL']:
        logger.error(f"Invalid side: {side}. Must be BUY or SELL")
        return False
    return True

def validate_order_type(order_type: str) -> bool:
    """
    Validate order type
    
    Args:
        order_type: MARKET or LIMIT
        
    Returns:
        bool: True if valid
    """
    order_type = order_type.upper()
    if order_type not in ['MARKET', 'LIMIT']:
        logger.error(f"Invalid order type: {order_type}. Must be MARKET or LIMIT")
        return False
    return True

def validate_quantity(quantity: float) -> bool:
    """
    Validate order quantity
    
    Args:
        quantity: Order quantity
        
    Returns:
        bool: True if valid
    """
    if quantity <= 0:
        logger.error(f"Quantity must be positive: {quantity}")
        return False
    if quantity > 1000000:  # Reasonable upper limit
        logger.warning(f"Large quantity: {quantity}")
    return True

def validate_price(price: float) -> bool:
    """
    Validate order price
    
    Args:
        price: Order price
        
    Returns:
        bool: True if valid
    """
    if price <= 0:
        logger.error(f"Price must be positive: {price}")
        return False
    return True

def validate_order_params(symbol: str, 
                         side: str, 
                         order_type: str, 
                         quantity: float, 
                         price: Optional[float] = None) -> Tuple[bool, str]:
    """
    Validate all order parameters
    
    Args:
        symbol: Trading pair symbol
        side: BUY or SELL
        order_type: MARKET or LIMIT
        quantity: Order quantity
        price: Order price (required for LIMIT)
        
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    errors = []
    
    # Validate each parameter
    if not validate_symbol(symbol):
        errors.append(f"Invalid symbol: {symbol}")
    
    if not validate_side(side):
        errors.append(f"Invalid side: {side}")
    
    if not validate_order_type(order_type):
        errors.append(f"Invalid order type: {order_type}")
    
    if not validate_quantity(quantity):
        errors.append(f"Invalid quantity: {quantity}")
    
    # Price validation for LIMIT orders
    if order_type.upper() == 'LIMIT':
        if price is None:
            errors.append("Price is required for LIMIT orders")
        elif not validate_price(price):
            errors.append(f"Invalid price: {price}")
    
    if errors:
        error_msg = "; ".join(errors)
        logger.error(f"Validation failed: {error_msg}")
        return False, error_msg
    
    logger.info(f"Order parameters validated: {symbol} {side} {order_type} {quantity} {price}")
    return True, "Valid"