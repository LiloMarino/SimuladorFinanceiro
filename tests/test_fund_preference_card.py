"""O card da emissão na página da gestora acompanha o direito de preferência que o jogador já usou."""

from __future__ import annotations

from decimal import Decimal

from backend.features.ventures.share_views import issuance_status
from tests.test_fund_book import MemoryFunds, Setup, isolated, memory  # noqa: F401
from tests.test_fund_issuance import ANA, CARLA, TICKER, _issuable


def _issuance_of(setup: Setup, viewer):
    """O bloco da emissão que o card lê no detalhe da gestora, como o jogador `viewer` o vê."""
    return issuance_status(setup.book.get(TICKER), viewer, setup.engine.current_date)


def test_the_card_shrinks_the_right_with_the_purchase_and_keeps_the_others(
    memory: MemoryFunds,  # noqa: F811
):
    """Direito de 20 cotas: a compra de 5 deixa 15 no card da Ana (20 com 5 compradas) e não mexe no da Carla."""
    setup = _issuable(memory)
    setup.book.announce_issuance(TICKER, Decimal(200))

    before = _issuance_of(setup, ANA)
    assert before is not None
    assert (before.my_rights, before.my_bought) == (20, 0)

    setup.book.subscribe_issuance(TICKER, ANA, Decimal(5))

    ana = _issuance_of(setup, ANA)
    carla = _issuance_of(setup, CARLA)
    assert ana is not None and carla is not None
    assert (ana.my_rights, ana.my_bought) == (20, 5)
    assert (carla.my_rights, carla.my_bought) == (10, 0)
    assert ana.sold == 5
