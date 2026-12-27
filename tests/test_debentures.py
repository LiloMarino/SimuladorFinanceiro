"""As contas da debênture: a nota, as taxas, o preço do dia, o calote e as emissões do mês."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core.enum import CreditGrade, DebentureKind
from backend.core.money import cents
from backend.features.banks.rules import PEAK_GDP, PEAK_UNEMPLOYMENT
from backend.features.debentures.default import draw_default, monthly_default_chance
from backend.features.debentures.grade import (
    company_grade,
    grade_of_coverage,
    grade_of_leverage,
    grade_of_score,
    stock_risk,
    stock_score,
)
from backend.features.debentures.issuance import (
    IssuerCandidate,
    kind_of,
    monthly_issuances,
)
from backend.features.debentures.price import (
    annual_rate,
    index_of,
    mark_factor,
    market_value,
    spread_of,
)
from backend.features.debentures.rules import (
    COVERAGE_FLOORS,
    GRADE_SPREAD,
    LEVERAGE_CEILINGS,
    STOCK_MIN_SESSIONS,
    STOCK_SCORE_CEILINGS,
)
from backend.features.economy.growth import NEUTRAL_UNEMPLOYMENT, TREND

D = Decimal
STEP = D("0.01")

# ------------------------------------------------- nota da ação


@pytest.mark.parametrize(
    ("volatility", "drawdown", "grade"),
    [
        # Os dois exemplos da regra
        (D("0.30"), D("0.15"), CreditGrade.A),
        (D("0.70"), D("0.60"), CreditGrade.CCC),
    ],
)
def test_stock_grade_examples(
    volatility: Decimal, drawdown: Decimal, grade: CreditGrade
) -> None:
    assert grade_of_score(stock_score(volatility, drawdown)) is grade


@pytest.mark.parametrize(("ceiling", "grade"), STOCK_SCORE_CEILINGS)
def test_stock_grade_limits(ceiling: Decimal, grade: CreditGrade) -> None:
    """No teto a nota ainda vale; um centésimo acima, cai uma."""
    order = [g for _, g in STOCK_SCORE_CEILINGS] + [CreditGrade.CCC]
    assert grade_of_score(ceiling) is grade
    assert grade_of_score(ceiling + STEP) is order[order.index(grade) + 1]


def _closes(daily: list[Decimal]) -> list[Decimal]:
    closes = [D(100)]
    for change in daily:
        closes.append(closes[-1] * (1 + change))
    return closes


def test_stock_risk_reads_volatility_and_drawdown() -> None:
    # Sobe e desce 2% alternado, depois cai 30% de uma vez
    closes = _closes([D("0.02") if i % 2 else D("-0.02") for i in range(251)])
    closes.append(closes[-1] * D("0.7"))
    risk = stock_risk(closes)
    assert risk is not None
    assert risk.volatility == pytest.approx(D("0.40"), abs=D("0.08"))
    assert risk.drawdown >= D("0.30")
    assert risk.grade is grade_of_score(risk.score)


def test_stock_risk_flat_price_is_aaa() -> None:
    risk = stock_risk([D(10)] * 300)
    assert risk is not None
    assert risk.volatility == 0
    assert risk.drawdown == 0
    assert risk.grade is CreditGrade.AAA


def test_stock_without_six_months_has_no_grade() -> None:
    assert stock_risk([D(10)] * (STOCK_MIN_SESSIONS - 1)) is None
    assert stock_risk([D(10)] * STOCK_MIN_SESSIONS) is not None


def test_stock_risk_reads_only_twelve_months() -> None:
    # Um pico antigo, de mais de 12 meses, não conta na queda
    closes = [D(200)] * 50 + [D(100)] * 260
    risk = stock_risk(closes)
    assert risk is not None
    assert risk.drawdown == 0


# ------------------------------------------------- nota da empresa de jogador


@pytest.mark.parametrize(("floor", "grade"), COVERAGE_FLOORS)
def test_coverage_limits(floor: Decimal, grade: CreditGrade) -> None:
    """No piso a nota vale; um centésimo abaixo, cai uma."""
    order = [g for _, g in COVERAGE_FLOORS] + [CreditGrade.CCC]
    assert grade_of_coverage(floor) is grade
    assert grade_of_coverage(floor - STEP) is order[order.index(grade) + 1]


@pytest.mark.parametrize(("ceiling", "grade"), LEVERAGE_CEILINGS)
def test_leverage_limits(ceiling: Decimal, grade: CreditGrade) -> None:
    order = [g for _, g in LEVERAGE_CEILINGS] + [CreditGrade.B]
    assert grade_of_leverage(ceiling) is grade
    assert grade_of_leverage(ceiling + STEP) is order[order.index(grade) + 1]


def test_company_grade_by_coverage() -> None:
    grade = company_grade(
        months_alive=24,
        operating_profit_12m=D(50_000),
        interest_12m=D(10_000),
        debt=D(100_000),
        equity=D(200_000),
    )
    assert grade is CreditGrade.A


def test_company_grade_without_debt_uses_the_new_issue() -> None:
    # Sem juros pagos: R$ 100.000 a 15% ao ano dão R$ 15.000 de juros, cobertos 2 vezes
    grade = company_grade(
        months_alive=24,
        operating_profit_12m=D(30_000),
        interest_12m=D(0),
        debt=D(0),
        equity=D(200_000),
        new_debt=D(100_000),
        new_debt_rate=D("0.15"),
    )
    assert grade is CreditGrade.BB


def test_company_grade_adds_the_new_interest_to_the_paid_ones() -> None:
    # R$ 10.000 de juros de hoje e R$ 10.000 da emissão nova: o lucro cobre 2,5 vezes
    grade = company_grade(
        months_alive=24,
        operating_profit_12m=D(50_000),
        interest_12m=D(10_000),
        debt=D(100_000),
        equity=D(200_000),
        new_debt=D(100_000),
        new_debt_rate=D("0.10"),
    )
    assert grade is CreditGrade.BBB


def test_company_grade_without_any_debt_is_aaa() -> None:
    grade = company_grade(
        months_alive=24,
        operating_profit_12m=D(-5_000),
        interest_12m=D(0),
        debt=D(0),
        equity=D(200_000),
    )
    assert grade is CreditGrade.AAA


def test_young_company_grade_by_leverage() -> None:
    grade = company_grade(
        months_alive=6,
        operating_profit_12m=D(0),
        interest_12m=D(0),
        debt=D(30_000),
        equity=D(100_000),
        new_debt=D(20_000),
    )
    assert grade is CreditGrade.BBB


def test_young_company_with_no_equity_is_b() -> None:
    grade = company_grade(
        months_alive=6,
        operating_profit_12m=D(0),
        interest_12m=D(0),
        debt=D(10_000),
        equity=D(-1),
    )
    assert grade is CreditGrade.B


# ------------------------------------------------- taxas e preço do dia


def test_common_rate_composes_with_cdi() -> None:
    spread = spread_of(DebentureKind.COMMON, CreditGrade.A)
    assert spread == D("0.015")
    # (1 + 10%) x (1 + 1,5%) - 1
    assert annual_rate(D("0.10"), spread) == D("0.1165")
    assert index_of(DebentureKind.COMMON).value == "CDI"


def test_incentivized_rate() -> None:
    # Tesouro IPCA a 6% mais 60% dos 2,5% da BBB
    spread = spread_of(DebentureKind.INCENTIVIZED, CreditGrade.BBB, D("0.06"))
    assert spread == D("0.075")
    assert index_of(DebentureKind.INCENTIVIZED).value == "IPCA"


def test_spreads_grow_with_risk() -> None:
    spreads = list(GRADE_SPREAD.values())
    assert spreads == sorted(spreads)


def test_market_value_example() -> None:
    """R$ 10.000 a CDI + 1,5%, 504 dias úteis pela frente, a nota de A para CCC."""
    value = market_value(
        D(10_000),
        GRADE_SPREAD[CreditGrade.A],
        GRADE_SPREAD[CreditGrade.CCC],
        504,
    )
    assert cents(value) == D("9168.97")


def test_market_value_rises_when_the_grade_improves() -> None:
    assert mark_factor(D("0.06"), D("0.015"), 252) > 1


def test_market_value_is_the_curve_at_maturity() -> None:
    assert mark_factor(D("0.015"), D("0.06"), 0) == 1


# ------------------------------------------------- calote

NORMAL = {"unemployment": NEUTRAL_UNEMPLOYMENT, "gdp": TREND}
RECESSION = {"unemployment": PEAK_UNEMPLOYMENT, "gdp": PEAK_GDP}


@pytest.mark.parametrize("grade", [g for g in CreditGrade if g is not CreditGrade.CCC])
def test_only_ccc_defaults(grade: CreditGrade) -> None:
    assert monthly_default_chance(grade, **RECESSION) == 0
    for month in range(1, 13):
        draw = draw_default(
            seed=1, issuer="ABCD3", month=date(2020, month, 1), grade=grade, **RECESSION
        )
        assert not draw.defaulted


def test_ccc_default_chance() -> None:
    assert monthly_default_chance(CreditGrade.CCC, **NORMAL) == D("0.02")
    assert monthly_default_chance(CreditGrade.CCC, **RECESSION) == D("0.05")


def test_default_draw_repeats_and_recovers_in_range() -> None:
    draws = [
        draw_default(
            seed=7,
            issuer=f"T{i}",
            month=date(2021, 3, 1),
            grade=CreditGrade.CCC,
            **RECESSION,
        )
        for i in range(2000)
    ]
    again = draw_default(
        seed=7, issuer="T0", month=date(2021, 3, 1), grade=CreditGrade.CCC, **RECESSION
    )
    assert again == draws[0]
    defaults = [d for d in draws if d.defaulted]
    assert 0.03 < len(defaults) / len(draws) < 0.07
    recoveries = [d.recovery for d in defaults if d.recovery is not None]
    assert all(D("0.10") <= r <= D("0.70") for r in recoveries)
    assert sum(recoveries) / len(recoveries) == pytest.approx(D("0.40"), abs=D("0.05"))


# ------------------------------------------------- emissões do mês


def _candidates() -> list[IssuerCandidate]:
    return [
        IssuerCandidate("ENGY3", CreditGrade.A, "Utilidade Pública", "Geração"),
        IssuerCandidate(
            "AGUA3", CreditGrade.BBB, "Utilidade Pública", "Água e Saneamento"
        ),
        IssuerCandidate("RODO3", CreditGrade.AA, "Bens Industriais", "Rodovias"),
        IssuerCandidate("LOJA3", CreditGrade.B, "Consumo Cíclico", "Varejo"),
        IssuerCandidate("RUIM3", CreditGrade.CCC, "Consumo Cíclico", "Varejo"),
        IssuerCandidate("NOVA3", None, "Tecnologia da Informação", "Software"),
        IssuerCandidate("BANC4", CreditGrade.AAA, "Financeiro", "Bancos"),
    ]


def test_monthly_issuances() -> None:
    plans = monthly_issuances(
        seed=3,
        month=date(2022, 5, 1),
        candidates=_candidates(),
        recent_issuers={"BANC4"},
        room_capital=D(1_000_000),
    )
    assert len(plans) == 3
    tickers = {plan.ticker for plan in plans}
    assert len(tickers) == 3
    assert not tickers & {"RUIM3", "NOVA3", "BANC4"}
    total = sum(plan.volume for plan in plans)
    assert D(50_000) - 1 <= total <= D(150_000)
    assert all(2 <= plan.term_years <= 5 for plan in plans)
    again = monthly_issuances(
        seed=3,
        month=date(2022, 5, 1),
        candidates=list(reversed(_candidates())),
        recent_issuers={"BANC4"},
        room_capital=D(1_000_000),
    )
    assert again == plans


def test_fewer_issuers_than_three() -> None:
    plans = monthly_issuances(
        seed=3,
        month=date(2022, 5, 1),
        candidates=_candidates()[:1],
        recent_issuers=set(),
        room_capital=D(1_000_000),
    )
    assert [plan.ticker for plan in plans] == ["ENGY3"]


def test_a_small_room_gets_the_minimum_volume_in_each_issue() -> None:
    plans = monthly_issuances(
        seed=3,
        month=date(2022, 5, 1),
        candidates=_candidates(),
        recent_issuers=set(),
        room_capital=D(20_000),
    )
    assert [plan.volume for plan in plans] == [D(5000)] * 3


def _share_classes() -> list[IssuerCandidate]:
    tickers = ["PETR3", "PETR4", "TAEE11", "TAEE4", "VALE3", "BANK_A"]
    return [IssuerCandidate(ticker, CreditGrade.A) for ticker in tickers]


def test_one_company_issues_once_in_the_month() -> None:
    drawn: set[str] = set()
    for seed in range(100):
        plans = monthly_issuances(
            seed=seed,
            month=date(2022, 5, 1),
            candidates=_share_classes(),
            recent_issuers=set(),
            room_capital=D(1_000_000),
        )
        tickers = [plan.ticker for plan in plans]
        assert len({ticker.rstrip("0123456789") for ticker in tickers}) == 3
        drawn.update(tickers)
    # As duas ações de cada empresa têm a sua vez
    assert drawn == {candidate.ticker for candidate in _share_classes()}


def test_the_cooldown_covers_every_share_of_the_company() -> None:
    plans = monthly_issuances(
        seed=3,
        month=date(2022, 5, 1),
        candidates=_share_classes(),
        recent_issuers={"PETR3", "TAEE11"},
        room_capital=D(1_000_000),
    )
    assert {plan.ticker for plan in plans} == {"VALE3", "BANK_A"}


@pytest.mark.parametrize(
    ("sector", "segment", "kind"),
    [
        (
            "Utilidade Pública",
            "Utilities - Regulated Electric",
            DebentureKind.INCENTIVIZED,
        ),
        ("Utilidade Pública", "Água e Saneamento", DebentureKind.INCENTIVIZED),
        ("Bens Industriais", "Railroads", DebentureKind.INCENTIVIZED),
        ("Bens Industriais", "Exploração de Rodovias", DebentureKind.INCENTIVIZED),
        ("Consumo Cíclico", "Varejo", DebentureKind.COMMON),
        (None, None, DebentureKind.COMMON),
    ],
)
def test_incentivized_only_in_infrastructure(
    sector: str | None, segment: str | None, kind: DebentureKind
) -> None:
    assert kind_of(sector, segment) is kind
