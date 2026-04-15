from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValidationError("symbol is required")
    if not normalized.endswith("USDT"):
        raise ValidationError("symbol must be a USDT-M pair (for example: BTCUSDT)")
    return normalized


def validate_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError(f"side must be one of: {sorted(VALID_SIDES)}")
    return normalized


def validate_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(f"order type must be one of: {sorted(VALID_ORDER_TYPES)}")
    return normalized


def validate_positive_decimal(value: str, field_name: str) -> str:
    if value is None:
        raise ValidationError(f"{field_name} is required")

    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError(f"{field_name} must be a valid number") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than 0")

    # Keep numeric precision as entered while normalizing exponent notation.
    return format(parsed, "f")
