"""Input validation helpers for order parameters."""

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}


class ValidationError(ValueError):
    """Raised when order parameters fail validation."""


def validate_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None = None,
) -> None:
    """
    Validate order parameters and raise ValidationError with a clear message
    on the first failure found.
    """
    errors: list[str] = []

    # Symbol
    if not symbol or not symbol.strip():
        errors.append("--symbol is required (e.g. BTCUSDT).")

    # Side
    if side.upper() not in VALID_SIDES:
        errors.append(f"--side must be one of {sorted(VALID_SIDES)}; got '{side}'.")

    # Order type
    if order_type.upper() not in VALID_ORDER_TYPES:
        errors.append(
            f"--type must be one of {sorted(VALID_ORDER_TYPES)}; got '{order_type}'."
        )

    # Quantity
    if quantity is None or quantity <= 0:
        errors.append("--quantity must be a positive number.")

    # Price rules per order type
    ot = order_type.upper()
    if ot == "LIMIT":
        if price is None or price <= 0:
            errors.append("--price is required and must be positive for LIMIT orders.")

    if ot == "STOP":
        if stop_price is None or stop_price <= 0:
            errors.append(
                "--stop-price is required and must be positive for STOP orders."
            )

    if errors:
        raise ValidationError("\n  • ".join(["Validation failed:"] + errors))
