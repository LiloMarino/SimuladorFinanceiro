"""Dinheiro em Decimal: o modo de arredondamento é sempre explícito."""

from decimal import ROUND_CEILING, ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

from backend.core.money import CENT, round_cents, to_decimal


def test_the_cent_is_one_hundredth():
    assert Decimal("0.01") == CENT


def test_half_even_and_down_differ_at_the_half_cent():
    value = Decimal("2.345")

    assert round_cents(value, ROUND_HALF_EVEN) == Decimal("2.34")
    assert round_cents(value, ROUND_DOWN) == Decimal("2.34")
    assert round_cents(Decimal("2.355"), ROUND_HALF_EVEN) == Decimal("2.36")
    assert round_cents(Decimal("2.355"), ROUND_DOWN) == Decimal("2.35")


def test_the_rounding_mode_decides_the_result():
    value = Decimal("0.125")

    assert round_cents(value, ROUND_HALF_EVEN) == Decimal("0.12")
    assert round_cents(value, ROUND_HALF_UP) == Decimal("0.13")
    assert round_cents(value, ROUND_CEILING) == Decimal("0.13")
    assert round_cents(value, ROUND_DOWN) == Decimal("0.12")


def test_round_cents_keeps_two_decimal_places():
    assert str(round_cents(Decimal(5), ROUND_HALF_EVEN)) == "5.00"


def test_to_decimal_reads_the_float_by_its_text():
    assert to_decimal(0.1) == Decimal("0.1")
    assert to_decimal("19.99") == Decimal("19.99")
