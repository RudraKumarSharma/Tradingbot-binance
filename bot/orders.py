from dataclasses import dataclass

from bot.client import BinanceFuturesClient
from bot.validators import (
    validate_order_type,
    validate_positive_decimal,
    validate_side,
    validate_symbol,
)


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None


class OrderService:
    """Application service for validating and placing orders."""

    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def validate_order(self, request: OrderRequest) -> OrderRequest:
        symbol = validate_symbol(request.symbol)
        side = validate_side(request.side)
        order_type = validate_order_type(request.order_type)
        quantity = validate_positive_decimal(request.quantity, "quantity")

        price = request.price
        if order_type == "LIMIT":
            price = validate_positive_decimal(request.price, "price")

        return OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

    def place_order(self, request: OrderRequest) -> dict:
        validated = self.validate_order(request)
        return self.client.place_order(
            symbol=validated.symbol,
            side=validated.side,
            order_type=validated.order_type,
            quantity=validated.quantity,
            price=validated.price,
        )
