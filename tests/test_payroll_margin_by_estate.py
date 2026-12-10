"""A soma das parcelas do consignado respeita os 35% do salário líquido com patrimônio pequeno ou grande; o limite de dívida da nota vale por cima da margem."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.features.credit.rules import PAYROLL_MARGIN
from tests.test_bots import in_match, person, refusal, room, rules, started  # noqa: F401
from tests.test_payroll_simulation import net_salary, servant_match

pytestmark = pytest.mark.usefixtures("room")

TERM = 24


def installments_total(sim, ana) -> Decimal:
    return sim.quote_payroll(
        in_match(ana), ana.client_id, Decimal(1000), TERM
    ).margin_used


def test_with_a_small_estate_the_debt_limit_stops_the_loan_before_the_margin(
    monkeypatch,
):
    sim, ana = servant_match(monkeypatch, starting_cash=Decimal(1000))
    quote = sim.quote_payroll(in_match(ana), ana.client_id, Decimal(1000), TERM)
    # A margem comportaria muito mais do que o patrimônio deixa dever
    assert quote.max_amount > quote.debt_limit_room > 0

    assert "limite de dívida" in refusal(
        lambda: sim.contract_payroll(
            in_match(ana), ana.client_id, quote.debt_limit_room + Decimal(1), TERM
        )
    )
    sim.contract_payroll(in_match(ana), ana.client_id, quote.debt_limit_room, TERM)

    assert installments_total(sim, ana) <= net_salary(sim, ana) * PAYROLL_MARGIN


def test_with_a_large_estate_the_thirty_five_percent_is_the_ceiling_of_the_installments(
    monkeypatch,
):
    sim, ana = servant_match(monkeypatch, starting_cash=Decimal(1_000_000))
    margin = net_salary(sim, ana) * PAYROLL_MARGIN
    quote = sim.quote_payroll(in_match(ana), ana.client_id, Decimal(1000), TERM)
    assert quote.margin == margin
    assert quote.debt_limit_room > quote.max_amount

    assert "margem" in refusal(
        lambda: sim.contract_payroll(
            in_match(ana), ana.client_id, quote.max_amount * 2, TERM
        )
    )
    sim.contract_payroll(in_match(ana), ana.client_id, quote.max_amount, TERM)

    assert installments_total(sim, ana) <= margin
    after = sim.quote_payroll(in_match(ana), ana.client_id, Decimal(1000), TERM)
    assert after.margin_free == margin - installments_total(sim, ana)
    assert "margem" in refusal(
        lambda: sim.contract_payroll(in_match(ana), ana.client_id, Decimal(1000), TERM)
    )
