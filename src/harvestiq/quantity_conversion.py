from decimal import Decimal, InvalidOperation

BAG_KG = {"paddy": Decimal("37.5"), "wheat": Decimal("50")}
KILOGRAMS_PER_QUINTAL = Decimal("100")


def to_quintals(quantity, unit, crop=None):
    """Convert a Qtl or Bags quantity to Decimal quintals."""
    try:
        amount = Decimal(str(quantity))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("quantity must be numeric") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError("quantity must be finite and non-negative")

    normalized_unit = str(unit).strip().casefold()
    if normalized_unit in {"qtl", "quintal", "quintals"}:
        return amount
    if normalized_unit != "bags":
        raise ValueError(f"unsupported quantity unit: {unit}")

    normalized_crop = str(crop or "").strip().casefold()
    if normalized_crop not in BAG_KG:
        raise ValueError("crop must be paddy or wheat when unit is Bags")
    return amount * BAG_KG[normalized_crop] / KILOGRAMS_PER_QUINTAL
