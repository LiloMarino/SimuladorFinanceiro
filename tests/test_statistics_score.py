"""Nota geral: faixas por métrica, média por eixo, soma dos eixos (D10)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal, localcontext

import pytest

from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.player_history import PlayerHistoryDTO
from backend.features.statistics import risk
from backend.features.statistics.ranking import build_overview
from backend.features.statistics.score import (
    BANDS,
    MIN_SCORE_DAYS,
    annualize_market,
    build_score,
    player_score,
    rebuild,
    score_history,
)
from tests.conftest import SetIndicator
from tests.fakes import closes_of

BAND = {band.metric: band for band in BANDS}


def axis_points(score, axis: str):
    return next(a.points for a in score.axes if a.axis == axis)


@pytest.mark.parametrize(
    ("metric", "zero", "hundred"),
    [
        ("return_over_cdi", "-0.10", "0.10"),
        ("max_drawdown", "0.50", "0"),
        ("time_underwater", "252", "0"),
        ("sharpe_ratio", "-1", "2"),
    ],
)
def test_band_ends_are_zero_and_one_hundred_points(metric, zero, hundred):
    band = BAND[metric]

    assert band.points(Decimal(zero)) == 0
    assert band.points(Decimal(hundred)) == 100


def test_points_have_a_floor_and_no_ceiling():
    """Drawdown de 60% não fica negativo; 20 p.p. acima do CDI valem 150."""
    assert BAND["max_drawdown"].points(Decimal("0.60")) == 0
    assert BAND["return_over_cdi"].points(Decimal("0.20")) == 150
    assert BAND["max_drawdown"].points(Decimal("0.20")) == 60


def test_axis_is_the_mean_of_its_measured_metrics():
    """Retorno: 150 e 50 → 100. Sortino sem dado sai da média da Eficiência."""
    score = build_score(
        {
            "return_over_cdi": Decimal("0.20"),
            "return_over_ibov": Decimal("0"),
            "sharpe_ratio": Decimal("0.5"),
            "sortino_ratio": None,
        }
    )

    assert axis_points(score, "return") == 100
    assert axis_points(score, "efficiency") == 50
    assert axis_points(score, "risk") is None
    assert score.total == 150


def test_total_is_the_sum_of_the_decomposition():
    score = build_score(
        {
            "return_over_cdi": Decimal("0.05"),
            "return_over_ibov": Decimal("-0.03"),
            "max_drawdown": Decimal("0.20"),
            "annual_volatility": Decimal("0.16"),
            "time_underwater": Decimal(126),
            "worst_month": Decimal("-0.05"),
            "months_above_cdi": Decimal("0.75"),
            "positive_months": Decimal("0.8"),
            "sharpe_ratio": Decimal("0.5"),
            "sortino_ratio": Decimal("0.8"),
        }
    )

    assert axis_points(score, "risk") == (60 + 60 + 50 + 75) / Decimal(4)
    assert axis_points(score, "consistency") == Decimal("77.5")
    assert score.total == sum(a.points for a in score.axes if a.points is not None)
    for axis in score.axes:
        measured = [m.points for m in axis.metrics if m.points is not None]
        assert axis.points == sum(measured) / len(measured)


def history(networths: list[str]) -> list[PatrimonialHistoryDTO]:
    start = date(2020, 1, 1)
    return [
        PatrimonialHistoryDTO(
            snapshot_date=start + timedelta(days=offset),
            total_networth=Decimal(n),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(n),
            total_contribution=Decimal(0),
        )
        for offset, n in enumerate(networths)
    ]


def test_score_waits_for_the_minimum_sample(indicators: SetIndicator):
    """62 retornos ainda não têm nota; 63 já têm."""
    short = history(["10000"] * MIN_SCORE_DAYS)
    enough = history(["10000"] * (MIN_SCORE_DAYS + 1))

    assert player_score(short) is None
    assert player_score(enough) is not None


def oscillating(days: int) -> list[str]:
    """Patrimônio que sobe e desce, para a nota mudar de um mês para outro."""
    return [str(10000 + (i % 7) * 37 + i * 3) for i in range(days)]


def test_near_zero_networth_does_not_inflate_the_score(indicators: SetIndicator):
    """
    De 30.000 a 0,01 e de volta a 7.500 no meio de 63 pregões parados: a ida e a
    volta contam como oscilação: Sharpe e Sortino saem negativos, a volatilidade dá
    0 ponto e a nota fica na casa das dezenas, e não dos milhões.
    """
    networths = ["30000"] * 31 + ["0.01", "7500"] + ["7500"] * 31

    score = player_score(history(networths))

    assert score is not None
    metrics = {m.metric: m for a in score.axes for m in a.metrics}
    sharpe, sortino = metrics["sharpe_ratio"].value, metrics["sortino_ratio"].value
    assert sharpe is not None and sharpe < 0
    assert sortino is not None and sortino < 0
    assert metrics["annual_volatility"].points == 0
    assert score.total < 100


def test_score_history_ends_at_todays_score(indicators: SetIndicator):
    """O último ponto é a nota sobre todos os snapshots, no último dia."""
    days = history(oscillating(150))
    score = player_score(days)

    points = score_history(closes_of(rebuild(days)))

    assert score is not None
    assert points[-1].date == days[-1].snapshot_date
    assert points[-1].value == score.total


def test_score_history_has_one_point_per_month_from_the_first_score(
    indicators: SetIndicator,
):
    """
    150 dias desde 01/01/2020 vão até 29/05. A nota pede 63 retornos (o índice 63,
    04/03), então janeiro e fevereiro ficam de fora: fim de março, de abril e o
    último dia.
    """
    points = score_history(closes_of(rebuild(history(oscillating(150)))))

    assert [p.date for p in points] == [
        date(2020, 3, 31),
        date(2020, 4, 30),
        date(2020, 5, 29),
    ]


def test_score_history_is_empty_before_the_minimum_sample(indicators: SetIndicator):
    short = closes_of(rebuild(history(["10000"] * MIN_SCORE_DAYS)))
    enough = closes_of(rebuild(history(["10000"] * (MIN_SCORE_DAYS + 1))))

    assert score_history(short) == []
    assert len(score_history(enough)) == 1


def test_ranking_puts_players_without_score_last(indicators: SetIndicator):
    """Quem já tem nota vem antes, mesmo com retorno menor; o retorno desempata."""
    scored = PlayerHistoryDTO(
        player_nickname="Ana",
        color="chart-1",
        simulation_id=1,
        simulation_name="A",
        starting_cash=Decimal("10000"),
        goal_net_worth=Decimal("100000"),
        history=history(["10000"] * (MIN_SCORE_DAYS + 1)),
        stats=rebuild(history(["10000"] * (MIN_SCORE_DAYS + 1)))[-1],
    )
    unscored = PlayerHistoryDTO(
        player_nickname="Lilo",
        color="chart-1",
        simulation_id=2,
        simulation_name="B",
        starting_cash=Decimal("10000"),
        goal_net_worth=Decimal("100000"),
        history=history(["10000", "12000"]),
        stats=rebuild(history(["10000", "12000"]))[-1],
    )

    report = build_overview([unscored, scored])

    assert [p.player_nickname for p in report.players] == ["Ana", "Lilo"]
    assert report.players[1].score is None
    assert report.min_score_days == MIN_SCORE_DAYS


@pytest.mark.parametrize(
    ("cumulative", "periods"),
    [("0.1234567890123", 63), ("-0.25", 120), ("0.10", 252), ("-1", 63), ("0", 70)],
)
def test_the_market_annualization_equals_the_direct_computation(cumulative, periods):
    value = Decimal(cumulative)
    direct = risk.annualize_growth(value, periods)

    for _ in range(2):
        cached = annualize_market(value, periods)
        assert cached == direct
        assert str(cached) == str(direct)


def test_the_market_annualization_follows_the_precision_of_the_context():
    value = Decimal("0.1234567890123")
    default = annualize_market(value, 63)

    with localcontext() as context:
        context.prec = 10
        short = annualize_market(value, 63)
        assert short == risk.annualize_growth(value, 63)

    assert short != default
    assert annualize_market(value, 63) == default


def test_equal_values_with_different_scales_keep_their_own_result():
    assert str(annualize_market(Decimal("0.10"), 252)) == str(
        risk.annualize_growth(Decimal("0.10"), 252)
    )
    assert str(annualize_market(Decimal("0.1"), 252)) == str(
        risk.annualize_growth(Decimal("0.1"), 252)
    )
