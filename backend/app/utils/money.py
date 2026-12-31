from decimal import ROUND_HALF_UP, Decimal


def to_minor_units(amount: Decimal | str | int | float, decimals: int = 2) -> int:
    dec = Decimal(str(amount))
    factor = Decimal(10) ** decimals
    return int((dec * factor).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def from_minor_units(minor: int, decimals: int = 2) -> Decimal:
    factor = Decimal(10) ** decimals
    return Decimal(minor) / factor


def split_installments(total_minor: int, count: int) -> list[int]:
    """Round installments down; the first installment absorbs the remainder."""
    if count <= 0:
        raise ValueError("Installment count must be positive.")
    base, remainder = divmod(total_minor, count)
    parts = [base] * count
    parts[0] += remainder
    return parts
