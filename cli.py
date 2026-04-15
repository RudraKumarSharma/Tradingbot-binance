import argparse
import os
import sys

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError, NetworkError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import OrderRequest, OrderService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place BUY/SELL MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol (for example: BTCUSDT)")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Order price (required for LIMIT)")

    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key (defaults to BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret (defaults to BINANCE_API_SECRET env var)",
    )
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures base URL",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to log file",
    )

    return parser


def print_request_summary(order: OrderRequest) -> None:
    print("\nOrder Request Summary")
    print("-" * 24)
    print(f"Symbol     : {order.symbol}")
    print(f"Side       : {order.side}")
    print(f"Type       : {order.order_type}")
    print(f"Quantity   : {order.quantity}")
    if order.order_type == "LIMIT":
        print(f"Price      : {order.price}")


def print_response_details(response: dict) -> None:
    print("\nOrder Response Details")
    print("-" * 24)
    print(f"Order ID   : {response.get('orderId')}")
    print(f"Status     : {response.get('status')}")
    print(f"ExecutedQty: {response.get('executedQty')}")
    print(f"Avg Price  : {response.get('avgPrice')}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_file)

    if not args.api_key or not args.api_secret:
        print(
            "Failure: API credentials are required. Provide --api-key/--api-secret or set BINANCE_API_KEY and BINANCE_API_SECRET.",
            file=sys.stderr,
        )
        return 2

    try:
        request = OrderRequest(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        client = BinanceFuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
            base_url=args.base_url,
        )
        service = OrderService(client)

        validated_request = service.validate_order(request)
        print_request_summary(validated_request)

        response = service.place_order(validated_request)
        print_response_details(response)

        print("\nSuccess: order placed successfully.")
        return 0

    except ValidationError as exc:
        print(f"Failure: invalid input: {exc}", file=sys.stderr)
        return 2
    except NetworkError as exc:
        print(f"Failure: network error: {exc}", file=sys.stderr)
        return 3
    except BinanceAPIError as exc:
        print(f"Failure: exchange error: {exc}", file=sys.stderr)
        return 4
    except Exception as exc:
        print(f"Failure: unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
