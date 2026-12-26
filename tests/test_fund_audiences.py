"""Os dois públicos da sobra no livro de uma gestora: taxas e distribuição em vigor, SELIC do dia, rendimentos dos meses fechados e a tela."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core.dto.fund import FundDistributionDTO
from backend.core.enum import FundAudience, FundAudienceDrag, FundRiskType
from backend.core.fund_reference import IncomeRecord, maker_leftover
from backend.features.funds import fund_book as fund_book_module
from backend.features.funds.fund_book import FundBook, cdi_growth
from tests.test_fund_book import MemoryFunds, _setup, isolated, memory
from tests.test_fund_estimate import NO_BOTS, estimator
from tests.test_fund_issuance import (
    ENDS_ON,
    NAV,
    TICKER,
    _issuable,
    _run_sessions,
)

TODAY = date(2021, 6, 1)


def _performance(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setattr(
        FundBook, "_performance", lambda self, fund, nav, today: Decimal(value)
    )


def _cum_date(month: int) -> date:
    """A data-com do mês `month` contado desde janeiro de 2020."""
    return date(2020 + month // 12, month % 12 + 1, 28)


def _months(*paid: str | None) -> list[FundDistributionDTO]:
    """Um rendimento por mês com o pago por cota; nulo é o apurado que ainda não foi pago."""
    return [
        FundDistributionDTO(
            cum_date=_cum_date(month),
            realized_profit=Decimal(0),
            rate=Decimal("0.95"),
            quotas=Decimal(1000),
            per_quota=Decimal(1),
            paid_per_quota=None if value is None else Decimal(value),
            paid=None if value is None else Decimal(value) * 1000,
            paid_on=None if value is None else _cum_date(month) + timedelta(days=5),
        )
        for month, value in enumerate(paid)
    ]


def _record(memory: MemoryFunds, *paid: str | None):
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.distributions = _months(*paid)
    return fund, setup.book.audiences(fund, NAV, TODAY).income


def test_the_income_record_takes_only_the_months_already_paid(memory: MemoryFunds):
    fund, record = _record(memory, "1", "0", "1", None)

    assert (record.months, record.paid_months) == (3, 2)
    # R$ 2 pagos por cota num PL de R$ 100
    assert record.paid_yield == pytest.approx(0.02)
    listed_on = fund.terms.listed_on
    assert listed_on is not None
    assert record.cdi == pytest.approx(float(cdi_growth(listed_on, _cum_date(2)) - 1))


def test_the_income_record_takes_only_the_last_twelve_closed_months(
    memory: MemoryFunds,
):
    _, record = _record(memory, "5", "5", *["1"] * 12)

    assert (record.months, record.paid_months) == (12, 12)
    assert record.paid_yield == pytest.approx(0.12)
    assert record.cdi == pytest.approx(
        float(cdi_growth(_cum_date(1), _cum_date(13)) - 1)
    )


@pytest.mark.parametrize(("paid", "factor"), [(2, 1.0), (3, 0.5)])
def test_the_income_audience_judges_from_the_third_closed_month(
    memory: MemoryFunds, paid: int, factor: float
):
    _, record = _record(memory, *["0"] * paid)

    assert record.factor == factor


def test_the_growth_audience_looks_at_the_terms_in_force(memory: MemoryFunds):
    """A troca pedida de taxa e de distribuição só conta a partir do mês em que vale."""
    setup = _issuable(memory)
    setup.book.set_fees(TICKER, Decimal("0.01"), Decimal("0.10"))
    setup.book.set_distribution(TICKER, Decimal("0.5"))
    fund = setup.book.get(TICKER)

    costs = setup.book.audiences(fund, NAV, TODAY).costs

    assert (costs.management_fee, costs.performance_fee) == (1.0, 1.0)
    assert costs.distribution == pytest.approx(0.95)


def test_the_fees_are_measured_against_the_caps_of_the_room(memory: MemoryFunds):
    setup = _issuable(memory)
    setup.book._max_management_fee = Decimal("0.04")
    setup.book._max_performance_fee = Decimal(0)

    costs = setup.book.audiences(setup.book.get(TICKER), NAV, TODAY).costs

    assert (costs.management_fee, costs.performance_fee) == (0.5, 0.0)


@pytest.mark.parametrize(("selic", "share"), [("0.02", 0.65), ("0.14", 0.35)])
def test_the_money_of_each_audience_follows_the_selic_of_the_day(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch, selic: str, share: float
):
    setup = _issuable(memory)
    monkeypatch.setattr(
        fund_book_module, "annual_index_rate", lambda *_, **__: Decimal(selic)
    )

    audiences = setup.book.audiences(setup.book.get(TICKER), NAV, TODAY)

    assert audiences.income_share == pytest.approx(share)


def test_the_estimate_is_what_the_maker_buys_with_both_audiences(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    """Desempenho de 5 pontos (10%) com as taxas no teto e 95% distribuído, sem meses fechados."""
    _performance(monkeypatch, "0.05")
    setup = _issuable(memory)
    setup.book.announce_issuance(TICKER, Decimal(200))
    fund = setup.book.get(TICKER)
    setup.tick(date(2020, 1, 20))
    estimate = estimator(setup, NO_BOTS).estimate(fund, Decimal(200), NAV, None)
    maker_before = fund.account.maker_quotas

    _run_sessions(setup, ENDS_ON.day)

    # Metade para cada público: renda leva 50% da parte dela e crescimento 25,8%
    assert estimate is not None
    assert fund.account.maker_quotas - maker_before == estimate.quotas_max == 75


def test_the_screen_tells_who_the_fund_attracts_and_what_repels_the_other(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    _performance(monkeypatch, "0.05")
    setup = _issuable(memory)

    view = setup.book.audiences_view(setup.book.get(TICKER))

    assert view is not None
    assert view.attracts == [FundAudience.INCOME]
    assert view.drag is FundAudienceDrag.MANAGEMENT_FEE
    assert view.drag_cap_fraction == 1.0
    assert view.income_share == pytest.approx(0.5)
    assert view.income_reach == 1.0


def test_the_screen_shows_both_audiences_in_a_tie_and_none_without_performance(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "management_fee": Decimal("0.01"),
            "performance_fee": Decimal("0.10"),
            "distribution_rate": Decimal("0.5"),
        }
    )
    _performance(monkeypatch, "0.05")
    tie = setup.book.audiences_view(fund)
    _performance(monkeypatch, "0")
    none = setup.book.audiences_view(fund)

    assert tie is not None and none is not None
    assert tie.attracts == [FundAudience.INCOME, FundAudience.GROWTH]
    assert (tie.drag, tie.drag_cap_fraction) == (None, None)
    assert none.attracts == []
    assert none.drag is None


def test_the_preview_judges_the_fund_with_the_asked_distribution(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    """Taxas em metade do teto: distribuir 95% afasta o crescimento, 50% empata e 0% o atrai."""
    _performance(monkeypatch, "0.05")
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "management_fee": Decimal("0.01"),
            "performance_fee": Decimal("0.10"),
            "distribution_rate": Decimal("0.95"),
        }
    )

    today = setup.book.audiences_view(fund)
    tie = setup.book.audiences_view(fund, Decimal("0.5"))
    none_paid = setup.book.audiences_view(fund, Decimal(0))

    assert today is not None and tie is not None and none_paid is not None
    assert (today.attracts, today.drag) == (
        [FundAudience.INCOME],
        FundAudienceDrag.DISTRIBUTION,
    )
    assert tie.attracts == [FundAudience.INCOME, FundAudience.GROWTH]
    assert (none_paid.attracts, none_paid.drag) == (
        [FundAudience.GROWTH],
        FundAudienceDrag.SHORT_HISTORY,
    )
    assert fund.terms.distribution_rate == Decimal("0.95")


@pytest.mark.parametrize("quotas", [0, 1000])
def test_a_fund_not_yet_on_the_market_is_seen_with_an_assumed_performance(
    memory: MemoryFunds, quotas: int
):
    """Supõe 5% acima do CDI: renda, sem meses fechados, compra metade da parte dela; crescimento, com as taxas no teto e 95% distribuído, 0,5 x (1,5 - 2,95 / 3)."""
    setup = _setup(memory, quotas=quotas)

    view = setup.book.audiences_view(setup.book.get(TICKER))

    assert view is not None
    assert view.assumed_performance == 0.05
    assert view.attracts == [FundAudience.INCOME]
    assert (view.income_interest, view.growth_interest) == pytest.approx(
        (0.5, 0.2583), abs=1e-4
    )


def test_a_fund_not_yet_on_the_market_is_judged_by_what_the_manager_already_asked(
    memory: MemoryFunds,
):
    setup = _setup(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "pending_management_fee": Decimal(0),
            "pending_performance_fee": Decimal(0),
            "pending_distribution_rate": Decimal("0.6"),
            "pending_from": date(2021, 7, 1),
        }
    )

    asked = setup.book.audiences_view(fund)
    preview = setup.book.audiences_view(fund, Decimal(0))

    assert asked is not None and preview is not None
    assert (asked.management_fee, asked.performance_fee, asked.distribution_rate) == (
        Decimal(0),
        Decimal(0),
        Decimal("0.6"),
    )
    assert asked.growth_interest == pytest.approx(0.65)
    assert (preview.distribution_rate, preview.growth_interest) == (
        Decimal(0),
        pytest.approx(0.75),
    )
    assert fund.terms.management_fee == Decimal("0.02")


def test_the_requests_of_a_fund_on_the_market_only_count_when_they_take_effect(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    _performance(monkeypatch, "0.05")
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "pending_distribution_rate": Decimal(0),
            "pending_from": date(2021, 7, 1),
        }
    )

    view = setup.book.audiences_view(fund)

    assert view is not None
    assert view.assumed_performance is None
    assert view.distribution_rate == fund.terms.distribution_rate == Decimal("0.95")


@pytest.mark.parametrize(
    ("risk_type", "quotas"),
    [
        (FundRiskType.CONSERVATIVE, 454),
        (FundRiskType.STOCK, 372),
        (FundRiskType.MULTIMARKET, 291),
    ],
)
def test_the_riskier_type_reaches_less_of_who_seeks_income(
    memory: MemoryFunds,
    monkeypatch: pytest.MonkeyPatch,
    risk_type: FundRiskType,
    quotas: int,
):
    """A Aurora da documentação: rende 5% acima do CDI, cobra o teto e paga 8% com o CDI em 10%."""
    monkeypatch.setattr(
        fund_book_module, "annual_index_rate", lambda *_, **__: Decimal("0.08")
    )
    monkeypatch.setattr(
        FundBook, "_income_record", lambda *_: IncomeRecord(12, 12, 0.08, 0.10)
    )
    _performance(monkeypatch, "0.05")
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "management_fee": Decimal("0.02"),
            "performance_fee": Decimal("0.20"),
            "distribution_rate": Decimal("0.95"),
            "risk_type": risk_type,
        }
    )

    reference = setup.book._reference(fund, NAV, TODAY)

    assert maker_leftover(Decimal(1000), reference) == quotas


@pytest.mark.parametrize(
    ("performance", "interest"),
    # Sem meses fechados, renda tem fator 1; com as taxas zeradas e 95% distribuído, crescimento 1,5 - 0,95 / 3
    [("0.05", (0.5, 0.5917)), ("0", (0.0, 0.0))],
)
def test_the_view_says_what_part_of_its_money_each_audience_puts_in(
    memory: MemoryFunds,
    monkeypatch: pytest.MonkeyPatch,
    performance: str,
    interest: tuple[float, float],
):
    """O tipo da gestora decide o alcance do dinheiro; o interesse de cada público é o mesmo em todos."""
    _performance(monkeypatch, performance)
    setup = _issuable(memory)
    fund = setup.book.get(TICKER)
    fund.terms = fund.terms.model_copy(
        update={
            "management_fee": Decimal(0),
            "performance_fee": Decimal(0),
            "distribution_rate": Decimal("0.95"),
            "risk_type": FundRiskType.MULTIMARKET,
        }
    )

    view = setup.book.audiences_view(fund)

    assert view is not None
    assert (view.income_interest, view.growth_interest) == pytest.approx(
        interest, abs=1e-4
    )
