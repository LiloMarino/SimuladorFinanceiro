"""O imposto sobre o lucro da empresa e do banco dos jogadores segue a política do governo."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import CompanySector, MeasureKind, MeasureStatus
from backend.features.companies.rules import tax_rate
from backend.features.government import budget, promises, spending
from backend.features.government.measures import apply_measure
from backend.features.government.state import Measure
from backend.features.tax_policy import DEFAULT_TAX_POLICY, SectorRule, TaxPolicy
from tests import test_bank_book, test_companies
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

LOWER_CORPORATE = replace(DEFAULT_TAX_POLICY, corporate_rate=Decimal("0.25"))
RETAIL_MARKET = ("Consumo Cíclico", "Specialty Retail")


def with_rules(*rules: SectorRule) -> TaxPolicy:
    return replace(LOWER_CORPORATE, sector_rules=rules)


def discount(sector: str, segment: str | None, points: str) -> SectorRule:
    return SectorRule(sector, segment, exempt=False, extra=Decimal(points))


@pytest.mark.parametrize(
    ("corporate", "csll", "company", "bank"),
    [
        ("0.34", "0.11", "0.34", "0.45"),
        ("0.25", "0.11", "0.25", "0.36"),
        ("0.34", "0", "0.34", "0.34"),
        ("0.34", "0.20", "0.34", "0.54"),
    ],
)
def test_the_company_pays_the_corporate_rate_and_the_bank_adds_its_csll(
    corporate, csll, company, bank
):
    policy = replace(
        DEFAULT_TAX_POLICY,
        corporate_rate=Decimal(corporate),
        bank_csll_rate=Decimal(csll),
    )

    assert {tax_rate(sector, policy) for sector in CompanySector} == {Decimal(company)}
    assert policy.bank_rate == Decimal(bank)


@pytest.mark.parametrize(
    ("rule", "expected"),
    [
        (discount(*RETAIL_MARKET, "-0.05"), "0.20"),
        (discount("Consumo Cíclico", None, "0.10"), "0.35"),
        (discount(*RETAIL_MARKET, "-0.40"), "0"),
        (SectorRule(*RETAIL_MARKET, exempt=True), "0"),
        # Outro setor e outro segmento do mesmo setor
        (SectorRule("Energia", None, exempt=True), "0.25"),
        (SectorRule("Consumo Cíclico", "Residential Construction", True), "0.25"),
    ],
)
def test_the_sector_rule_reaches_the_company_of_that_sector(rule, expected):
    assert tax_rate(CompanySector.RETAIL, with_rules(rule)) == Decimal(expected)


def test_a_sector_rule_leaves_the_bank_and_the_other_companies_alone():
    policy = with_rules(SectorRule("Materiais Básicos", None, exempt=True))

    assert tax_rate(CompanySector.EXPORTER, policy) == 0
    assert tax_rate(CompanySector.INDUSTRY, policy) == Decimal("0.25")
    assert policy.bank_rate == Decimal("0.36")


def test_the_bank_csll_measure_changes_only_the_bank():
    day = date(2020, 1, 1)
    measure = Measure(
        id=1,
        kind=MeasureKind.BANK_CSLL_RATE,
        value=Decimal("0.05"),
        before=None,
        sector=None,
        segment=None,
        proposer_id=1,
        term_start=day,
        proposed=day,
        status=MeasureStatus.APPROVED,
        effective=day,
    )

    policy = apply_measure(DEFAULT_TAX_POLICY, measure)

    assert policy == replace(DEFAULT_TAX_POLICY, bank_csll_rate=Decimal("0.05"))


def test_the_bank_csll_goes_from_zero_to_twenty_points():
    assert spending.floor_of(MeasureKind.BANK_CSLL_RATE) == 0
    assert promises.limit_of(MeasureKind.BANK_CSLL_RATE) == Decimal("0.20")


def test_the_bank_csll_is_a_slice_of_the_tax_on_profit():
    rows = {row.key: row for row in budget.tax_rows(DEFAULT_TAX_POLICY)}
    without = replace(DEFAULT_TAX_POLICY, bank_csll_rate=Decimal(0))

    assert rows["BANK_CSLL"].revenue == Decimal("0.001")
    assert rows["CORPORATE_INCOME"].revenue + rows["BANK_CSLL"].revenue == (
        budget.CORPORATE_INCOME.revenue(DEFAULT_TAX_POLICY.corporate_rate)
    )
    assert budget.game_revenue(DEFAULT_TAX_POLICY) - budget.game_revenue(
        without
    ) == Decimal("0.001")


def test_without_government_the_company_keeps_the_default_rate(
    started,  # noqa: F811
):
    sim, _, _ = test_companies.open_room()

    for sector in CompanySector:
        assert test_companies.book(sim).tax_rate(sector, sim._current_date) == Decimal(
            "0.34"
        )


def test_the_company_month_is_taxed_by_the_policy_in_force(
    started,  # noqa: F811
):
    sim, ana, _ = test_companies.open_room()
    sim._engine.use_tax_policy(lambda _: LOWER_CORPORATE)
    company = test_companies.found(sim, ana)

    test_companies.next_month(sim)

    [month] = test_companies.months(company)
    assert month.tax > 0
    before_tax = month.profit + month.tax
    assert month.tax == (before_tax * Decimal("0.25")).quantize(month.tax)


def test_the_bank_month_is_taxed_by_the_policy_in_force(
    started,  # noqa: F811
):
    sim, ana = empty_match(rules={"bank_enabled": True, "funds_enabled": False})
    sim._engine.use_tax_policy(lambda _: LOWER_CORPORATE)
    bank = test_bank_book.found(sim, ana)

    while sim._current_date < date(2004, 7, 2):
        sim.next_tick()

    months = repository.bank.months(bank.terms.id)
    assert months
    for month in months:
        assert month.tax > 0
        before_tax = month.profit + month.tax
        assert month.tax == (before_tax * Decimal("0.36")).quantize(month.tax)
    assert test_bank_book.book(sim).tax_rate(sim._current_date) == Decimal("0.36")
