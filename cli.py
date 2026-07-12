#!/usr/bin/env python3
"""
CLI Entry Point for Trading Bot
"""
import sys
import os
import argparse
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Add the parent directory to path to import bot package
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot import (
    BinanceFuturesClient,
    OrderManager,
    validate_order_params,
    setup_logging
)

# Load environment variables
load_dotenv()

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Binance Futures Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET BUY order
  python cli.py -s BTCUSDT -b BUY -t MARKET -q 0.001

  # Place a LIMIT SELL order
  python cli.py -s BTCUSDT -b SELL -t LIMIT -q 0.001 -p 50000

  # Get account info
  python cli.py --account-info
        """
    )
    
    # Required arguments
    parser.add_argument(
        '-s', '--symbol',
        type=str,
        help='Trading pair symbol (e.g., BTCUSDT)'
    )
    
    parser.add_argument(
        '-b', '--side',
        type=str,
        choices=['BUY', 'SELL'],
        help='Order side: BUY or SELL'
    )
    
    parser.add_argument(
        '-t', '--type',
        type=str,
        choices=['MARKET', 'LIMIT'],
        help='Order type: MARKET or LIMIT'
    )
    
    parser.add_argument(
        '-q', '--quantity',
        type=float,
        help='Order quantity'
    )
    
    parser.add_argument(
        '-p', '--price',
        type=float,
        help='Order price (required for LIMIT orders)'
    )
    
    # Optional arguments
    parser.add_argument(
        '--account-info',
        action='store_true',
        help='Get account information'
    )
    
    parser.add_argument(
        '--api-key',
        type=str,
        help='Binance API key (can also set via BINANCE_API_KEY env var)'
    )
    
    parser.add_argument(
        '--api-secret',
        type=str,
        help='Binance API secret (can also set via BINANCE_API_SECRET env var)'
    )
    
    parser.add_argument(
        '--log-file',
        type=str,
        default='logs/trading_bot.log',
        help='Log file path (default: logs/trading_bot.log)'
    )
    
    parser.add_argument(
        '--reduce-only',
        action='store_true',
        help='Set order as reduce-only'
    )
    
    return parser.parse_args()

def get_api_credentials(args) -> tuple:
    """
    Get API credentials from arguments or environment variables
    
    Args:
        args: Parsed command line arguments
        
    Returns:
        tuple: (api_key, api_secret)
    """
    api_key = args.api_key or os.getenv('BINANCE_API_KEY')
    api_secret = args.api_secret or os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("ERROR: API credentials required!")
        print("Please provide via:")
        print("  --api-key and --api-secret arguments, OR")
        print("  BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)
    
    return api_key, api_secret

def main():
    """Main entry point"""
    args = parse_arguments()
    
    # Setup logging
    logger = setup_logging(args.log_file)
    logger.info("=" * 50)
    logger.info("Trading Bot Started")
    logger.info("=" * 50)
    
    try:
        # Get API credentials
        api_key, api_secret = get_api_credentials(args)
        
        # Initialize client
        logger.info("Initializing Binance Futures Testnet client...")
        client = BinanceFuturesClient(api_key, api_secret)
        
        # Check account info if requested
        if args.account_info:
            account_info = client.get_account_info()
            print("\nAccount Information:")
            print("=" * 50)
            print(f"Total Wallet Balance: {account_info.get('totalWalletBalance', 'N/A')}")
            print(f"Total Unrealized PnL: {account_info.get('totalUnrealizedProfit', 'N/A')}")
            print(f"Total Margin Balance: {account_info.get('totalMarginBalance', 'N/A')}")
            print(f"Available Balance: {account_info.get('availableBalance', 'N/A')}")
            print("=" * 50)
            return
        
        # Validate required arguments for order placement
        if not all([args.symbol, args.side, args.type, args.quantity]):
            logger.error("Missing required arguments for order placement")
            print("\nERROR: For order placement, you must provide:")
            print("  - symbol (-s)")
            print("  - side (-b)")
            print("  - type (-t)")
            print("  - quantity (-q)")
            print("\nUse --help for more information.")
            sys.exit(1)
        
        # Validate parameters
        is_valid, error_msg = validate_order_params(
            args.symbol,
            args.side,
            args.type,
            args.quantity,
            args.price
        )
        
        if not is_valid:
            print(f"\nValidation Error: {error_msg}")
            sys.exit(1)
        
        # Create order manager
        order_manager = OrderManager(client)
        
        # Place order
        logger.info(f"Placing {args.type} {args.side} order for {args.quantity} {args.symbol}")
        if args.type.upper() == 'LIMIT':
            logger.info(f"Price: {args.price}")
        
        order_response = order_manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            reduce_only=args.reduce_only
        )
        
        # Print order summary
        order_manager.print_order_summary(order_response)
        
        # Log success
        logger.info(f"Order completed successfully: {order_response.get('orderId')}")
        logger.info("=" * 50)
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        print("\n\nOrder cancelled by user.")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\nERROR: {e}")
        print("Check logs for more details.")
        sys.exit(1)

if __name__ == "__main__":
    main()