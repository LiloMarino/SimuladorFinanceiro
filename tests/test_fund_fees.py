from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.features.funds.fees import (
    management_fee,
    performance_charge,
    split_payable,
)

LISTED = date(2020, 1, 2)


def _charge(
    nav: str,
    *,
    mark: str = "100",
    mark_on: date = LISTED,
    today: date = date(2020, 7, 1),
    cdi_growth: str = "1.05",
    quotas: str = "1000",
    rate: str = "0.20",
    paid: str = "0",
):
    return performance_charge(
        nav=Decimal(nav),
        quotas=Decimal(quotas),
        rate=Decimal(rate),
        high_water_mark=Decimal(mark),
        high_water_mark_on=mark_on,
        today=today,
        cdi_growth=Decimal(cdi_growth),
        drained_per_quota=Decimal(paid),
    )


def test_management_fee_is_charged_on_all_the_quotas():
    """A taxa de administração incide sobre o patrimônio inteiro: 2% ao ano sobre R$ 100 x
    1.000 cotas em circulação dá R$ 166,66 no mês."""
    fee = management_fee(Decimal(100), Decimal(1000), Decimal("0.02"))

    assert fee == Decimal("166.66")


def test_management_fee_is_zero_without_quotas():
    assert management_fee(Decimal(100), Decimal(0), Decimal("0.02")) == 0


def test_performance_fee_not_charged_when_quota_falls_and_recovers():
    """A cota cai de R$ 100 para R$ 80 e volta a R$ 100: a linha d'água, corrigida pelo CDI,
    fica acima de R$ 100 e não há taxa; marca e data ficam como estavam."""
    fall = _charge("80")
    assert fall.fee == 0
    assert (fall.high_water_mark, fall.high_water_mark_on) == (Decimal(100), LISTED)

    recovery = _charge("100", today=date(2021, 1, 4), cdi_growth="1.12")

    assert recovery.fee == 0
    assert (recovery.high_water_mark, recovery.high_water_mark_on) == (
        Decimal(100),
        LISTED,
    )


def test_performance_fee_is_rate_on_excess_over_the_line_for_all_the_quotas():
    """Com a cota a R$ 130 e a linha a R$ 105, a taxa é 20% do excedente de R$ 25 sobre as
    1.000 cotas em circulação: R$ 5.000; a marca d'água passa a ser o PL depois da taxa."""
    result = _charge("130")

    assert result.fee == Decimal("5000.00")
    assert result.high_water_mark == Decimal("130") - Decimal("5000") / 1000
    assert result.high_water_mark_on == date(2020, 7, 1)


def test_performance_fee_grows_with_the_quotas_in_circulation():
    """A base são todas as cotas em circulação, de quem for: a mesma alta sobre o dobro de
    cotas rende o dobro de taxa."""
    small = _charge("130", quotas="1000")
    big = _charge("130", quotas="2000")

    assert big.fee == 2 * small.fee


def test_performance_fee_uses_the_new_mark_next_semester():
    """Depois da cobrança a marca sobe e o semestre seguinte só cobra o que passar dela
    corrigida pelo CDI."""
    first = _charge("130")
    flat = _charge(
        "126.40",
        mark=str(first.high_water_mark),
        mark_on=first.high_water_mark_on,
        today=date(2021, 1, 4),
        cdi_growth="1.06",
    )

    assert first.high_water_mark == Decimal(125)
    assert flat.fee == 0
    assert flat.high_water_mark == first.high_water_mark
    assert flat.high_water_mark_on == first.high_water_mark_on


def test_performance_fee_counts_the_yield_paid_as_part_of_the_return():
    """A cota a R$ 120 com R$ 10 de rendimento pago por cota rende o mesmo retorno total de
    uma cota a R$ 130 que nada pagou: a taxa é a mesma, R$ 5.000, e a marca d'água fica na
    mesma conta."""
    distributing = _charge("120", paid="10")
    retaining = _charge("130")

    assert distributing.fee == retaining.fee == Decimal("5000.00")
    assert distributing.high_water_mark == retaining.high_water_mark


def test_performance_fee_ignores_a_yield_that_does_not_beat_the_line():
    """Retorno total de R$ 100 + R$ 3 de rendimento fica abaixo da linha de R$ 105: sem taxa."""
    result = _charge("100", paid="3")

    assert result.fee == 0
    assert result.high_water_mark == Decimal(100)


def test_payable_split_pays_what_the_cash_covers_and_owes_the_rest():
    assert split_payable(Decimal(100), Decimal(300)) == (Decimal(100), Decimal(0))
    assert split_payable(Decimal(100), Decimal(40)) == (Decimal(40), Decimal(60))


def test_payable_split_owes_all_without_positive_cash():
    assert split_payable(Decimal(100), Decimal(0)) == (Decimal(0), Decimal(100))
    assert split_payable(Decimal(100), Decimal(-50)) == (Decimal(0), Decimal(100))
