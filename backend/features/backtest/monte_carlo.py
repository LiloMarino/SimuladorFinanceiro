"""
A rodada de muitos futuros: o mesmo grupo de estratégias joga cada futuro gerado,
um por semente, e o patrimônio final de cada uma é comparado ao do 100% CDI do
mesmo futuro.

Cada futuro roda numa partida de rascunho. O futuro mora na cópia da série dessa
partida, que lê só o real da série comum; ao fim do futuro a partida e a cópia
saem do banco.
"""

import contextlib
import logging
import random
import statistics
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from threading import Event
from uuid import uuid4

from backend.core import repository
from backend.core.dto.backtest import BacktestConfigDTO, BacktestParticipantDTO
from backend.core.dto.monte_carlo import (
    DEFAULT_SEED_START,
    MAX_ROUND_PARTICIPANTS,
    NEW_SEED_CEILING,
    NEW_SEED_FLOOR,
    REFERENCE_NICKNAME,
    MonteCarloOutcomeDTO,
    MonteCarloSummaryDTO,
)
from backend.core.enum import BacktestPriceImpact, StrategyKey
from backend.core.exceptions.http_exceptions import (
    ServiceUnavailableError,
    UnprocessableEntityError,
)
from backend.core.indicators import ensure_indicator_coverage
from backend.core.player_colors import MAX_PLAYERS, first_free_color
from backend.core.repository.series_version import forget_own_future
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.user_manager import BotConfig
from backend.features.backtest import config as backtest_config
from backend.features.backtest import service as backtest_service
from backend.features.import_data import future
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.statistics.score import MIN_SCORE_DAYS

logger = logging.getLogger(__name__)

# Segundos entre as conferências do cancelamento enquanto um futuro corre
CANCEL_POLL_SECONDS = 0.25
CENT = Decimal("0.01")

type Seat = tuple[BacktestParticipantDTO, BotConfig]


class RoundCancelledError(Exception):
    """A rodada foi cancelada: nada do futuro em andamento fica no banco."""


@dataclass(frozen=True)
class RoundPlan:
    """A rodada pronta para correr: o período de cada futuro e os grupos de estratégias, cada um com o 100% CDI na última cadeira."""

    years: int
    seed_start: int
    future_count: int
    price_impact: BacktestPriceImpact
    starting_cash: Decimal
    monthly_contribution: Decimal
    start_date: date
    end_date: date
    groups: list[list[Seat]]


@dataclass(frozen=True)
class GroupOutcome:
    """O fim de um futuro para um grupo: o aportado e o patrimônio de cada cadeira, na ordem do grupo."""

    contributed: Decimal
    net_worths: list[Decimal]


@dataclass(frozen=True)
class FutureOutcome:
    seed: int
    groups: list[GroupOutcome]


def max_years() -> int:
    """O maior prazo de futuro que o gerador cobre."""
    return future.max_round_years(future.get_generator())


def pick_seed_start(future_count: int, taken: list[tuple[int, int]]) -> int:
    """Sorteia o começo de um bloco de sementes que nenhuma rodada salva usou."""
    while True:
        start = random.SystemRandom().randrange(NEW_SEED_FLOOR, NEW_SEED_CEILING)
        if all(
            start + future_count <= used or used + count <= start
            for used, count in taken
        ):
            return start


def seed_start_of(new_futures: bool, future_count: int) -> int:
    """A primeira semente: 1 nos futuros padrão; um bloco inédito nos futuros novos."""
    if not new_futures:
        return DEFAULT_SEED_START
    return pick_seed_start(future_count, repository.monte_carlo.seed_ranges())


def build_plan(
    participants: list[BacktestParticipantDTO],
    *,
    years: int,
    seed_start: int,
    future_count: int,
    price_impact: BacktestPriceImpact,
    starting_cash: Decimal,
    monthly_contribution: Decimal,
    group_size: int = MAX_ROUND_PARTICIPANTS,
) -> RoundPlan:
    """
    Confere o prazo contra o que o gerador cobre e divide as estratégias em grupos de
    até `group_size`, cada um com o 100% CDI. Participante sem cor recebe a primeira
    livre do grupo; qualquer problema sai como 422, antes de gravar algo.
    """
    generator = future.get_generator()
    limit = future.max_round_years(generator)
    if not 1 <= years <= limit:
        raise UnprocessableEntityError(
            f"O prazo de cada futuro vai de 1 a {limit} anos."
        )
    start_date = future.round_start(generator)
    end_date = future.round_end(start_date, years)
    if backtest_config.trading_days(start_date, end_date) < MIN_SCORE_DAYS:
        raise UnprocessableEntityError(
            f"O período precisa ter ao menos {MIN_SCORE_DAYS} pregões para a nota fazer sentido."
        )
    ensure_indicator_coverage(start_date)

    groups = [
        _seats_of(
            participants[first : first + group_size],
            start_date,
        )
        for first in range(0, len(participants), group_size)
    ]
    return RoundPlan(
        years=years,
        seed_start=seed_start,
        future_count=future_count,
        price_impact=price_impact,
        starting_cash=starting_cash,
        monthly_contribution=monthly_contribution,
        start_date=start_date,
        end_date=end_date,
        groups=groups,
    )


def _seats_of(
    participants: list[BacktestParticipantDTO], start_date: date
) -> list[Seat]:
    """As cadeiras de um grupo: as estratégias e, na última, o 100% CDI com a primeira cor livre."""
    if len(participants) + 1 > MAX_PLAYERS:
        raise UnprocessableEntityError(
            f"Cada partida tem {MAX_PLAYERS} cadeiras, e uma é do 100% CDI."
        )
    taken = {p.color for p in participants if p.color}
    colored = []
    for participant in participants:
        color = participant.color or first_free_color(taken)
        taken.add(color)
        colored.append(participant.model_copy(update={"color": color}))
    reference = BacktestParticipantDTO(
        nickname=REFERENCE_NICKNAME,
        color=first_free_color(taken),
        strategy_key=StrategyKey.FIXED_INCOME.value,
        params={},
    )
    return backtest_config.resolve_participants([*colored, reference], start_date)


def run(
    plan: RoundPlan,
    cancel: Event,
    on_future: Callable[[int, FutureOutcome], None] | None = None,
) -> list[FutureOutcome]:
    """
    Joga os futuros da rodada em fila, um de cada vez. O motor é da rodada do
    primeiro ao último futuro (`SimulationManager.reserve_engine` é de quem chama).
    """
    generator = future.get_generator()
    outcomes: list[FutureOutcome] = []
    for index in range(plan.future_count):
        if cancel.is_set():
            raise RoundCancelledError
        seed = plan.seed_start + index
        rows = future.round_rows(generator, seed, plan.end_date)
        groups = [_play(plan, group, rows, seed, cancel) for group in plan.groups]
        outcome = FutureOutcome(seed, groups)
        outcomes.append(outcome)
        if on_future is not None:
            on_future(index + 1, outcome)
    return outcomes


def _play(
    plan: RoundPlan,
    group: list[Seat],
    rows: list,
    seed: int,
    cancel: Event,
) -> GroupOutcome:
    """Um futuro para um grupo: grava a partida de rascunho, joga até o fim, lê o patrimônio e apaga tudo."""
    config = BacktestConfigDTO(
        name=f"rf-{uuid4().hex[:16]}",
        start_date=plan.start_date,
        end_date=plan.end_date,
        starting_cash=plan.starting_cash,
        monthly_contribution=plan.monthly_contribution,
        price_impact=plan.price_impact,
        participants=[seat for seat, _ in group],
    )
    settings = backtest_config.settings_of(config)
    simulation_id: int | None = None
    try:
        simulation_id = repository.simulation.create_simulation(
            settings, is_backtest=True, is_draft=True, random_seed=seed
        )
        repository.generated_future.write_version(simulation_id, rows)
        progress = backtest_service.prepare(
            simulation_id, settings, group, announces=False
        )
        simulation_controller.start()
        while not simulation_controller.closed.wait(CANCEL_POLL_SECONDS):
            if cancel.is_set():
                with contextlib.suppress(ValueError, ServiceUnavailableError):
                    simulation_controller.stop()
        if cancel.is_set():
            raise RoundCancelledError
        standing = progress.final_standing()
        if simulation_controller.last_reason != "completed" or standing is None:
            raise RuntimeError(f"O futuro da semente {seed} não chegou ao fim.")
        contributed, net_worths = standing
        return GroupOutcome(contributed, net_worths)
    finally:
        if simulation_id is not None:
            _drop(simulation_id)


def _drop(simulation_id: int) -> None:
    """Apaga a partida de rascunho, com a cópia da série dela, e esquece o que ela deixou em memória."""
    EventManager.drop_deferred(simulation_id)
    repository.simulation.delete(simulation_id)
    repository.economic.forget_version(simulation_id)
    repository.player.forget_simulation(simulation_id)
    forget_own_future(simulation_id)


def delete_leftover_drafts() -> None:
    """Apaga os rascunhos que um processo encerrado no meio de um futuro deixou."""
    ids = repository.simulation.delete_drafts()
    if ids:
        logger.warning("Rascunhos de rodada apagados na partida do backend: %s", ids)


def _outcome(net_worth: Decimal, contributed: Decimal) -> MonteCarloOutcomeDTO:
    return MonteCarloOutcomeDTO(
        net_worth=net_worth.quantize(CENT),
        return_on_contributed=float(net_worth / contributed - 1),
    )


def ratios_of(
    net_worths: list[Decimal], reference_net_worths: list[Decimal]
) -> list[Decimal]:
    """A razão contra o 100% CDI em cada futuro: 1,20 é terminar com 20% a mais que ele. `net_worths[i]` e `reference_net_worths[i]` são do futuro i."""
    return [
        value / cdi for value, cdi in zip(net_worths, reference_net_worths, strict=True)
    ]


def median_ratio_of(ratios: list[Decimal]) -> float:
    """A razão do futuro do meio: metade dos futuros terminou acima dela."""
    return float(statistics.median(ratios))


def summarize(
    participant: BacktestParticipantDTO,
    *,
    net_worths: list[Decimal],
    reference_net_worths: list[Decimal],
    contributed: Decimal,
    is_reference: bool,
) -> MonteCarloSummaryDTO:
    """
    O consolidado de um participante nos futuros: em quantos passou o 100% CDI (razão
    maior que 1), a mediana da razão e o patrimônio final no pior, no do meio e no
    melhor futuro dele. `net_worths[i]` e `reference_net_worths[i]` são do futuro i.
    """
    ratios = ratios_of(net_worths, reference_net_worths)
    return MonteCarloSummaryDTO(
        nickname=participant.nickname,
        color=participant.color,
        is_reference=is_reference,
        wins=None if is_reference else sum(1 for ratio in ratios if ratio > 1),
        futures=len(net_worths),
        median_ratio=None if is_reference else median_ratio_of(ratios),
        worst=_outcome(min(net_worths), contributed),
        median=_outcome(statistics.median(net_worths), contributed),
        best=_outcome(max(net_worths), contributed),
    )


def consolidate(
    plan: RoundPlan, outcomes: list[FutureOutcome]
) -> list[MonteCarloSummaryDTO]:
    """O consolidado de todos os grupos: cada estratégia contra o 100% CDI do próprio grupo e, por último, a linha do 100% CDI."""
    summaries: list[MonteCarloSummaryDTO] = []
    reference_row: MonteCarloSummaryDTO | None = None
    contributed = outcomes[0].groups[0].contributed
    for group_index, group in enumerate(plan.groups):
        reference = [o.groups[group_index].net_worths[-1] for o in outcomes]
        for seat_index, (participant, _) in enumerate(group):
            is_reference = seat_index == len(group) - 1
            if is_reference and group_index > 0:
                continue
            row = summarize(
                participant,
                net_worths=[
                    o.groups[group_index].net_worths[seat_index] for o in outcomes
                ],
                reference_net_worths=reference,
                contributed=contributed,
                is_reference=is_reference,
            )
            if is_reference:
                reference_row = row
            else:
                summaries.append(row)
    return [*summaries, *([reference_row] if reference_row else [])]
