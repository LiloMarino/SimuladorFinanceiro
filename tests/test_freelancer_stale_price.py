"""O aviso do Autônomo com o preço parado: vale quando o preço fica 5% ou mais atrás da referência, que sobe com o IPCA."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core.enum import Profession
from backend.core.freelancer import STALE_DEVIATION
from tests.test_bots import in_match, person, room, started  # noqa: F401
from tests.test_clt import turn_of_month
from tests.test_freelancer import freelancer_page
from tests.test_profession_mechanics import match

pytestmark = pytest.mark.usefixtures("room")


def test_the_warning_comes_exactly_when_the_price_is_five_percent_or_more_behind(
    monkeypatch,
):
    ana = person("Ana")
    sim = match(monkeypatch, inflation_adjusted=True, end_date=date(2006, 12, 31))
    sim.switch_profession(in_match(ana), Profession.FREELANCER)
    reference = freelancer_page(sim, ana).reference
    sim.set_price(in_match(ana), reference)

    assert Decimal("-0.05") == STALE_DEVIATION
    seen = {True: 0, False: 0}
    for _ in range(24):
        turn_of_month(sim)
        page = freelancer_page(sim, ana)
        # Parado, o preço perde para a referência; o aviso segue o desvio
        assert abs(page.deviation - (page.price / page.reference - 1)) < Decimal(
            "0.0001"
        )
        assert page.stale is (page.deviation <= STALE_DEVIATION)
        seen[page.stale] += 1

    assert seen[True] > 0 and seen[False] > 0
    assert freelancer_page(sim, ana).reference > reference


def test_a_price_readjusted_to_the_reference_clears_the_warning(monkeypatch):
    ana = person("Ana")
    sim = match(monkeypatch, inflation_adjusted=True, end_date=date(2006, 12, 31))
    sim.switch_profession(in_match(ana), Profession.FREELANCER)
    sim.set_price(in_match(ana), freelancer_page(sim, ana).reference)
    for _ in range(24):
        turn_of_month(sim)
    stalled = freelancer_page(sim, ana)
    assert stalled.stale and stalled.can_change_price

    sim.set_price(in_match(ana), stalled.reference)

    readjusted = freelancer_page(sim, ana)
    assert not readjusted.stale
    # Os preços são em centavos: o desvio fica no arredondamento
    assert abs(readjusted.deviation) < Decimal("0.0001")
