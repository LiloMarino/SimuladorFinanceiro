from __future__ import annotations

import math
import statistics
from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.daily_stats import DailyStats
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.player_history import PlayerHistoryDTO
from backend.core.enum import EquityEventType, IndicatorSeries
from backend.core.volatility import (
    DailyReturns,
    annual_volatility,
    daily_returns,
    log_return,
)
from backend.features.statistics import report as report_module
from backend.features.statistics import risk
from backend.features.statistics.report import (
    build_composition_report,
    build_risk_report,
)
from backend.features.statistics.score import rebuild
from tests.conftest import SetIndicator
from tests.fakes import daily_series, points_of

START = date(2020, 1, 1)


def history(
    *days: str | tuple[str, str], start: date = START
) -> list[PatrimonialHistoryDTO]:
    """Um snapshot por dia: patrimônio, ou (patrimônio, aporte acumulado)."""
    snapshots = []
    for offset, day in enumerate(days):
        networth, contribution = day if isinstance(day, tuple) else (day, "0")
        snapshots.append(
            PatrimonialHistoryDTO(
                snapshot_date=start + timedelta(days=offset),
                total_networth=Decimal(networth),
                total_equity=Decimal(0),
                total_fixed=Decimal(0),
                total_cash=Decimal(networth),
                total_contribution=Decimal(contribution),
            )
        )
    return snapshots


def returns_of(*days: str | tuple[str, str]) -> DailyReturns:
    return daily_returns(history(*days))


def rows_of(*days: str | tuple[str, str]) -> list[DailyStats]:
    """As linhas diárias do histórico, pelo mesmo passo que o motor roda."""
    return rebuild(history(*days))


@pytest.fixture(autouse=True)
def no_database(indicators: SetIndicator):
    """O CDI vem de séries em memória; sem `cdi(...)`, a série fica vazia."""


@pytest.fixture
def cdi(indicators: SetIndicator):
    """Fixa o CDI diário (em % ao dia) no período dos snapshots."""

    def set_rate(rate: str) -> None:
        indicators(
            IndicatorSeries.CDI,
            daily_series(START - timedelta(days=7), START + timedelta(days=90), rate),
        )

    return set_rate


def test_api_reports_drawdown_from_peak_to_trough(monkeypatch: pytest.MonkeyPatch):
    """Aceite do F11: pico de R$ 15.000 e vale de R$ 12.000 dão drawdown de 20%."""
    player = PlayerHistoryDTO(
        player_nickname="Lilo",
        color="chart-1",
        simulation_id=1,
        simulation_name="Simulação #1",
        starting_cash=Decimal("10000"),
        goal_net_worth=Decimal("100000"),
        history=history("10000", "15000", "12000"),
        stats=rebuild(history("10000", "15000", "12000"))[-1],
    )
    monkeypatch.setattr(
        repository.statistics, "get_players_history", lambda _ids: [player]
    )
    monkeypatch.setattr(
        repository.statistics,
        "get_players_daily",
        lambda _ids: {(1, "Lilo"): points_of(rebuild(player.history))},
    )
    monkeypatch.setattr(repository.simulation, "get_simulation", lambda _id: None)
    monkeypatch.setattr(repository.statistics, "get_players_credit", lambda _ids: {})

    monkeypatch.setattr(report_module, "MIN_SCORE_DAYS", 40)

    report = build_risk_report([1])

    assert report.min_score_days == 40
    assert report.players[0].max_drawdown == Decimal("0.2")
    assert [p.value for p in report.players[0].drawdown] == [0, Decimal("0.2")]


def test_contribution_does_not_hide_a_drop():
    """O aporte que repõe a queda não conta como recuperação: o drawdown continua 20%."""
    last = rows_of("10000", "15000", ("15000", "3000"))[-1]

    assert risk.max_drawdown(last) == Decimal("0.2")


def test_contribution_alone_is_not_return():
    """Patrimônio que só cresceu pelo aporte não rende nem cai."""
    last = rows_of("10000", ("11000", "1000"), ("12000", "2000"))[-1]

    assert risk.max_drawdown(last) == Decimal("0")
    assert risk.annual_volatility(last) == Decimal("0")


def test_flat_series_has_no_volatility_and_no_sharpe():
    """Sem oscilação não há risco para dividir: Sharpe e Sortino ficam indefinidos."""
    last = rows_of("10000", "10000", "10000")[-1]

    assert risk.annual_volatility(last) == Decimal("0")
    assert risk.sharpe_ratio(last) is None
    assert risk.sortino_ratio(last) is None


def test_volatility_and_sharpe_of_a_known_series(cdi):
    """Retornos de +2% e -1% em escala logarítmica, anualizados por 252."""
    cdi("0.04")
    last = rows_of("10000", "10200", "10098")[-1]
    volatility = risk.annual_volatility(last)
    sharpe = risk.sharpe_ratio(last)

    logs = [math.log(1.02), math.log(0.99)]
    expected_volatility = statistics.stdev(logs) * math.sqrt(252)
    cdi_daily = math.log(1.0004)
    assert volatility is not None and sharpe is not None
    assert float(volatility) == pytest.approx(expected_volatility)
    assert float(sharpe) == pytest.approx(
        (statistics.mean(logs) - cdi_daily) * 252 / expected_volatility
    )


def test_sortino_counts_only_days_below_cdi(cdi):
    """
    Só o dia de -1% rende menos que o CDI: o desvio para baixo é
    √((0² + excesso²) ÷ 2) e só ele entra no denominador.
    """
    cdi("0.04")
    sortino = risk.sortino_ratio(rows_of("10000", "10200", "10098")[-1])

    cdi_daily = math.log(1.0004)
    excesses = [math.log(1.02) - cdi_daily, math.log(0.99) - cdi_daily]
    downside = math.sqrt(excesses[1] ** 2 / 2) * math.sqrt(252)
    assert sortino is not None
    assert float(sortino) == pytest.approx(statistics.mean(excesses) * 252 / downside)


def test_a_drop_and_the_rise_that_undoes_it_cancel_in_the_average():
    """-50% e +100% deixam o patrimônio igual: a média dos retornos logarítmicos é 0."""
    days = returns_of("10000", "5000", "10000")

    assert [round(float(log_return(r)), 6) for _, r in days] == [
        round(-math.log(2), 6),
        round(math.log(2), 6),
    ]
    assert float(sum(log_return(r) for _, r in days)) == pytest.approx(0, abs=1e-20)


def test_near_zero_networth_counts_as_oscillation_and_not_as_gain(cdi):
    """
    O patrimônio vai de 30.000 a 0,01 e volta a 7.500 no meio de 63 pregões que
    rendem o CDI: a ida e a volta contam como risco, então Sharpe e Sortino saem
    negativos (com retorno simples, o dia da volta puxava os dois para milhares).
    """
    cdi("0.04")
    rate = Decimal("1.0004")
    before = [Decimal(30000) * rate**i for i in range(31)]
    after = [Decimal(7500) * rate**i for i in range(1, 32)]
    values = [*before, Decimal("0.01"), Decimal(7500), *after]
    last = rows_of(*[str(v) for v in values])[-1]

    sharpe = risk.sharpe_ratio(last)
    sortino = risk.sortino_ratio(last)

    assert sharpe is not None and sortino is not None
    assert sharpe < 0
    assert sortino < 0


def test_short_series_leaves_metrics_undefined():
    """Um dia não tem retorno; dois dias têm um retorno, o que não basta para medir oscilação."""
    one_day = rows_of("10000")[-1]
    two_days = rows_of("10000", "9000")[-1]

    assert risk.max_drawdown(one_day) is None
    assert risk.time_underwater(one_day) is None
    assert risk.annual_return(one_day) is None
    assert risk.max_drawdown(two_days) == Decimal("0.1")
    assert risk.annual_volatility(two_days) is None
    assert risk.sortino_ratio(two_days) is None


def test_time_underwater_is_the_longest_stretch_below_the_peak():
    """Cai no 2º dia e só volta ao topo no 5º: três pregões abaixo do pico."""
    rows = rows_of("100", "110", "100", "105", "108", "111", "105")

    assert risk.time_underwater(rows[-1]) == 3
    assert [round(d, 4) for _, d in risk.drawdown_curve(points_of(rows))] == [
        0,
        Decimal("0.0909"),
        Decimal("0.0455"),
        Decimal("0.0182"),
        0,
        Decimal("0.0541"),
    ]


def test_rolling_volatility_starts_after_a_full_window():
    """Com janela de 3 pregões, a primeira volatilidade sai no 3º retorno."""
    rows = rows_of("100", "102", "101", "104", "103")
    days = returns_of("100", "102", "101", "104", "103")
    rolling = risk.rolling_volatility(points_of(rows), window=3)

    assert [day for day, _ in rolling] == [days[2][0], days[3][0]]
    first = annual_volatility([r for _, r in days[:3]])
    assert first is not None
    assert float(rolling[0][1]) == pytest.approx(float(first))


def test_rolling_volatility_matches_the_sample_deviation_of_every_window():
    """A janela deslizante dá o mesmo desvio que refazer a conta de cada janela."""
    networths = [str(100 + (i * 7) % 11 - (i * 3) % 5) for i in range(40)]
    days = returns_of(*networths)
    rolling = risk.rolling_volatility(points_of(rows_of(*networths)), window=5)

    assert len(rolling) == len(days) - 4
    for index, (_, volatility) in enumerate(rolling):
        window = [r for _, r in days[index : index + 5]]
        expected = annual_volatility(window)
        assert expected is not None
        assert float(volatility) == pytest.approx(float(expected), abs=1e-12)


def test_annual_return_compounds_the_quota():
    """+1% ao dia em 2 pregões vira (1,01²)^(252/2) - 1."""
    annual = risk.annual_return(rows_of("100", "101", "102.01")[-1])

    assert annual is not None
    assert float(annual) == pytest.approx(1.01**252 - 1)


def test_monthly_returns_compound_days_and_cdi_by_calendar_month(cdi):
    """Janeiro sobe 10% e fevereiro cai 5%; o CDI de cada mês é composto dia a dia."""
    cdi("0.04")
    snapshots = [
        *history("100", "110", start=date(2020, 1, 30)),
        *history("104.5", start=date(2020, 2, 3)),
    ]
    months = risk.monthly_returns(daily_returns(snapshots))

    assert [(m.month, m.value) for m in months] == [
        (date(2020, 1, 1), Decimal("0.1")),
        (date(2020, 2, 1), Decimal("-0.05")),
    ]
    assert months[0].cdi == Decimal("0.0004")


def _holder(nickname: str, simulation_id: int = 1) -> PlayerHistoryDTO:
    return PlayerHistoryDTO(
        player_nickname=nickname,
        color="chart-1",
        simulation_id=simulation_id,
        simulation_name=f"Simulação #{simulation_id}",
        starting_cash=Decimal("10000"),
        goal_net_worth=Decimal("100000"),
        history=history("10000", "12000"),
        stats=rebuild(history("10000", "12000"))[-1],
    )


def _bought(ticker: str, quantity: str) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=1,
        player_id=1,
        event_date=START,
        ticker=ticker,
        event_type=EquityEventType.BUY,
        quantity=Decimal(quantity),
        price=Decimal(10),
        impact_factor=Decimal(1),
    )


def test_composition_reads_the_closes_once_per_simulation_and_day(
    monkeypatch: pytest.MonkeyPatch,
):
    """Jogadores da mesma partida com o mesmo último dia dividem uma só leitura dos fechamentos."""
    players = [_holder("Ana"), _holder("Bia"), _holder("Caio")]
    trades = {
        (1, "Ana"): [_bought("AAAA3", "10")],
        (1, "Bia"): [_bought("AAAA3", "5"), _bought("BBBB3", "2")],
        (1, "Caio"): [],
    }
    closes_calls: list[tuple[date, int | None]] = []

    def closes_on(day: date, simulation_id: int | None = None) -> dict[str, float]:
        closes_calls.append((day, simulation_id))
        return {"AAAA3": 20.0, "BBBB3": 50.0}

    monkeypatch.setattr(
        repository.statistics, "get_players_history", lambda _ids: players
    )
    monkeypatch.setattr(
        repository.statistics, "get_players_trades", lambda _ids: trades
    )
    monkeypatch.setattr(repository.stock, "get_classification", lambda: {})
    monkeypatch.setattr(repository.stock, "get_closes_on", closes_on)
    monkeypatch.setattr(
        repository.stock, "get_asset_classes", lambda _simulation_id: {}
    )
    monkeypatch.setattr(repository.simulation, "get_simulation", lambda _id: None)

    report = build_composition_report([1])

    assert closes_calls == [(START + timedelta(days=1), 1)]
    values = {
        player.player_nickname: {s.sector: s.value for s in player.sectors}
        for player in report.players
    }
    # Sem classificação, cada ativo cai no mesmo setor: valor = quantidade x fechamento
    totals = {
        nickname: sum(sectors.values(), Decimal(0))
        for nickname, sectors in values.items()
    }
    assert totals == {"Ana": Decimal(200), "Bia": Decimal(200), "Caio": Decimal(0)}
