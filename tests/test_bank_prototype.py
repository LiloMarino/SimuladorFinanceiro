from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import CashflowEventType, IndicatorSeries
from backend.core.indicators import annual_index_rate
from scripts import bank_prototype as bank
from scripts.calibrate_professions import months
from tests.test_bank_book import book, found, open_capture
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

TUNINGS = {
    "inicial": bank.load_tuning(bank.Tuning(), bank.INITIAL),
    "proposto": bank.Tuning(),
}


@pytest.mark.parametrize("tuning", TUNINGS.values(), ids=TUNINGS.keys())
@pytest.mark.parametrize("name", bank.POLICIES)
def test_balance_closes_every_month(name: str, tuning: bank.Tuning):
    """A simulação confere ativo = passivo + capital a cada mês, com o banco quebrando ou não."""
    scenario = bank.stress_scenario(recession_gdp=-0.06)
    bank.simulate(scenario, bank.POLICIES[name], tuning, bank.Book.of(tuning))


def test_open_balance_is_reported():
    """Um real sem origem no caixa derruba a conferência."""
    institution = bank.Bank(bank.Tuning(), bank.Book.of(bank.Tuning()))
    institution.check()
    institution.cash += 1
    with pytest.raises(AssertionError):
        institution.check()


@pytest.mark.slow
def test_a_careful_bank_earns_in_the_match_about_what_the_prototype_says(started):  # noqa: F811
    """Três anos do mesmo banco, no motor e no protótipo, sobre a mesma economia."""
    start, end = date(2001, 3, 1), date(2004, 3, 1)
    capital = Decimal(50_000)
    sim, ana = empty_match("Beto", start=start, rules={"bank_enabled": True})
    # A sala aportou o que o protótipo supõe: 400 mil de Beto e Ana, fora o do banco
    for player in repository.player.participants(sim.settings.id):
        extra = Decimal(380_000 if player.nickname == "Beto" else 40_000)
        sim._engine.add_cash(player.client_id, extra, CashflowEventType.CONTRIBUTION)
    institution = found(sim, ana, capital)
    # O plano é o de partida do banco, com as taxas do banco cuidadoso do protótipo
    cautious = bank.careful(None)  # pyright: ignore[reportArgumentType]
    book(sim).change_capture(
        institution,
        {
            product: choice.model_copy(update={"rate": Decimal(f"{rate:.2f}")})
            for (product, choice), rate in zip(
                open_capture("15000").items(), cautious.rates, strict=True
            )
        },
    )
    rows = []
    for day in months(start, end):
        macro = sim._macro.latest(day)
        rows.append(
            (
                float(annual_index_rate(IndicatorSeries.SELIC, day)),
                float(annual_index_rate(IndicatorSeries.CDI, day)),
                float(annual_index_rate(IndicatorSeries.IPCA, day)),
                float(macro.growth),
                float(macro.unemployment),
            )
        )
    while len(repository.bank.months(institution.terms.id)) < 36:
        sim.next_tick()

    records = repository.bank.months(institution.terms.id)
    opening = [capital, *(month.equity for month in records)]
    measured = [
        float(
            sum((m.profit for m in records[first : first + 12]), Decimal(0))
            / (sum(opening[first : first + 12], Decimal(0)) / 12)
        )
        for first in range(0, 36, 12)
    ]
    tuning = replace(bank.Tuning(), bank_capital=float(capital))
    expected = bank.simulate(
        bank.scenario_of("partida", "teste", rows),
        bank.careful,
        tuning,
        bank.Book.of(tuning),
    )

    assert book(sim).market.ventures
    assert expected.broke_month is None
    # A tolerância é de 4 pontos de ROE na média dos três anos: o motor anda de pregão em
    # pregão e o dono capta um volume fixo, o protótipo anda de mês em mês e capta só o que falta
    assert sum(measured) / 3 == pytest.approx(float(sum(expected.roe)) / 3, abs=0.04)
