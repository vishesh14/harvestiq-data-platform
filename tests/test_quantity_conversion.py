from decimal import Decimal
import pytest

from harvestiq.quantity_conversion import to_quintals


def test_qtl_is_retained():
    assert to_quintals("12.5", "Qtl") == Decimal("12.5")


def test_wheat_bag_converts_to_half_quintal():
    assert to_quintals(4, "Bags", "wheat") == Decimal("2.0")


def test_paddy_bag_converts_to_0375_quintal():
    assert to_quintals(4, "Bags", "paddy") == Decimal("1.500")


@pytest.mark.parametrize("quantity,unit,crop", [("abc", "Qtl", None), (-1, "Qtl", None), (1, "Bags", None), (1, "Tonnes", None)])
def test_invalid_inputs_are_rejected(quantity, unit, crop):
    with pytest.raises(ValueError):
        to_quintals(quantity, unit, crop)
