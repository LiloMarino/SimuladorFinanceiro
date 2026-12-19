"""
A rodada de muitos futuros: o mesmo grupo de estratégias joga cada futuro gerado,
um por semente, e o patrimônio final de cada uma é comparado ao do 100% CDI do
mesmo futuro.

Cada futuro roda numa partida de rascunho. O futuro mora na memória do processo, no
nome dessa partida, que lê do banco só o real da série comum e o que ela mesma grava;
ao fim do futuro a partida sai do banco e o futuro sai da memória.
"""

import contextlib
import logging
import math
import multiprocessing
import os
import random
import statistics
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from multiprocessing.synchronize import Event as ProcessEvent
from threading import Event
from uuid import uuid4

import psutil

from backend import config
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
from backend.core.dto.simulation import GOVERNMENT_MIN_YEARS
from backend.core.embedded_postgres import resolve_database_url
from backend.core.enum import BacktestPriceImpact, StrategyKey
from backend.core.exceptions.http_exceptions import (
    ServiceUnavailableError,
    UnprocessableEntityError,
)
from backend.core.indicators import ensure_indicator_coverage
from backend.core.player_colors import MAX_PLAYERS, first_free_color
from backend.core.repository.memory_future import MemoryFuture
from backend.core.repository.series_version import forget_in_memory, keep_in_memory
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.silent_broker import SilentBroker
from backend.core.runtime.user_manager import BotConfig
from backend.core.utils import required
from backend.features.backtest import config as backtest_config
from backend.features.backtest import service as backtest_service
from backend.features.backtest.fund_managers import FUND_MANAGERS
from backend.features.import_data import future
from backend.features.import_data.synthetic import MAX_TEMPERATURE, MIN_TEMPERATURE
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.statistics.score import MIN_SCORE_DAYS

logger = logging.getLogger(__name__)

# Segundos entre as conferências do cancelamento enquanto um futuro corre
CANCEL_POLL_SECONDS = 0.25
CENT = Decimal("0.01")
# O piso da razão na média geométrica: quem perdeu quase tudo (ou ficou com patrimônio
# negativo, na alavancagem) conta como 0,01, para o logaritmo existir
RATIO_FLOOR = 0.01

# O automático joga os futuros em até seis processos: de seis a oito o tempo da rodada cai
# 15% e de oito a doze mais 9%, enquanto a memória sobe com cada processo; a escolha manual
# da tela cobre quem quer mais. Dois núcleos ficam livres para o backend e o sistema, e
# nunca há mais processos que futuros.
MAX_ROUND_PROCESSES = 6
SPARE_CORES = 2

# A memória do pico de um processo da rodada, medida jogando futuros de 1 a 20 anos com 1 a
# 11 estratégias: base + anos * (por_ano + estratégias * por_estratégia_ano), em MB. A tela
# multiplica pelos processos; o erro contra o pico medido fica abaixo de 5%.
PROCESS_MEMORY_BASE_MB = 345.0
PROCESS_MEMORY_PER_YEAR_MB = 9.7
PROCESS_MEMORY_PER_STRATEGY_YEAR_MB = 1.18
MB = 1024 * 1024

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
    # O humor do gerador em todos os futuros da rodada: abaixo de 1 sorteia trechos mais calmos do passado, acima de 1 mais agitados
    temperature: float = future.ROUND_TEMPERATURE
    # Governo & Política e Gestoras ligados em cada futuro, com os gestores bots em cada grupo
    expansions: bool = False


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
    group_size: int | None = None,
    temperature: float = future.ROUND_TEMPERATURE,
    expansions: bool = False,
) -> RoundPlan:
    """
    Confere o prazo e a temperatura contra o que o gerador cobre e divide as estratégias
    em grupos de até `group_size`, cada um com o 100% CDI. Participante sem cor recebe a
    primeira livre do grupo; qualquer problema sai como 422, antes de gravar algo.

    Com `expansions`, cada futuro liga Governo & Política (que exige o prazo mínimo dele)
    e Gestoras, e cada grupo tem as cadeiras dos gestores bots além das dos participantes.
    """
    if group_size is None:
        group_size = max_group_size(expansions)
    if group_size > max_group_size(expansions):
        raise UnprocessableEntityError(
            f"Cada grupo tem no máximo {max_group_size(expansions)} participantes."
        )
    if not MIN_TEMPERATURE <= temperature <= MAX_TEMPERATURE:
        raise UnprocessableEntityError(
            f"A temperatura do futuro vai de {MIN_TEMPERATURE:g} a {MAX_TEMPERATURE:g}."
        )
    generator = future.get_generator()
    limit = future.max_round_years(generator)
    if not 1 <= years <= limit:
        raise UnprocessableEntityError(
            f"O prazo de cada futuro vai de 1 a {limit} anos."
        )
    if expansions and years < GOVERNMENT_MIN_YEARS:
        raise UnprocessableEntityError(
            f"Com as expansões ligadas o futuro tem {GOVERNMENT_MIN_YEARS} anos ou mais."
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
            expansions=expansions,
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
        temperature=temperature,
        expansions=expansions,
    )


def max_group_size(expansions: bool) -> int:
    """Os participantes de um grupo: as cadeiras da partida menos a do 100% CDI e, com expansões, as dos gestores bots."""
    managers = len(FUND_MANAGERS) if expansions else 0
    return MAX_ROUND_PARTICIPANTS - managers


def _seats_of(
    participants: list[BacktestParticipantDTO],
    start_date: date,
    *,
    expansions: bool = False,
) -> list[Seat]:
    """As cadeiras de um grupo: as estratégias e, na última, o 100% CDI com a primeira cor livre."""
    if len(participants) > max_group_size(expansions):
        raise UnprocessableEntityError(
            f"Cada partida tem {MAX_PLAYERS} cadeiras, e uma é do 100% CDI"
            + (" e três dos gestores bots." if expansions else ".")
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
    return backtest_config.resolve_participants(
        [*colored, reference], start_date, expansions=expansions
    )


def core_count() -> int:
    """Os núcleos do computador."""
    return os.cpu_count() or 1


def auto_processes() -> int:
    """Os processos do automático: o teto da rodada, com dois núcleos de folga."""
    return max(1, min(MAX_ROUND_PROCESSES, core_count() - SPARE_CORES))


def round_processes(future_count: int, chosen: int | None = None) -> int:
    """Quantos processos jogam os futuros da tela: o que o host escolheu ou, sem escolha, o automático; nunca mais que um por futuro."""
    return max(1, min(chosen or auto_processes(), future_count))


def check_processes(chosen: int | None) -> None:
    """A escolha do host vai de 1 aos núcleos do computador; qualquer outra sai como 422, antes de gravar algo."""
    if chosen is not None and chosen > core_count():
        raise UnprocessableEntityError(
            f"Os processos vão de 1 a {core_count()}: são os núcleos deste computador."
        )


def total_memory_mb() -> int:
    """A memória total do computador, em MB."""
    return psutil.virtual_memory().total // MB


def run(
    plan: RoundPlan,
    cancel: Event,
    on_future: Callable[[int, FutureOutcome], None] | None = None,
    processes: int = 1,
) -> list[FutureOutcome]:
    """
    Joga os futuros da rodada, na ordem das sementes. Com um processo, um de cada vez
    neste mesmo (o motor é da rodada do primeiro ao último futuro:
    `SimulationManager.reserve_engine` é de quem chama); com mais, cada processo joga
    um futuro por vez. `on_future(k, outcome)` avisa a cada futuro que acaba, com `k`
    futuros prontos até ali.
    """
    if processes > 1 and plan.future_count > 1:
        return _run_in_processes(plan, cancel, on_future, processes)
    outcomes: list[FutureOutcome] = []
    for index in range(plan.future_count):
        outcome = _play_future(plan, index, cancel)
        outcomes.append(outcome)
        if on_future is not None:
            on_future(index + 1, outcome)
    return outcomes


def _play_future(
    plan: RoundPlan, index: int, cancel: Event | ProcessEvent
) -> FutureOutcome:
    """O futuro de índice `index` da rodada, jogado por todos os grupos."""
    if cancel.is_set():
        raise RoundCancelledError
    seed = plan.seed_start + index
    rows = future.round_rows(
        future.get_generator(), seed, plan.end_date, plan.temperature
    )
    in_memory = repository.generated_future.in_memory(rows)
    groups = [_play(plan, group, in_memory, seed, cancel) for group in plan.groups]
    return FutureOutcome(seed, groups)


# O cancelamento que o processo da rodada compartilha com o pai; nasce no initializer
_process_cancel: ProcessEvent | None = None


def init_round_process(database_url: str, cancel: ProcessEvent) -> None:
    """Cada processo da rodada usa o banco do pai e fica sem aviso de tela nem log."""
    global _process_cancel
    config.env.postgres_url = database_url
    logging.disable(logging.CRITICAL)
    RealtimeBrokerManager.set_broker(SilentBroker())
    _process_cancel = cancel


def play_in_process(plan: RoundPlan, index: int) -> FutureOutcome:
    """O ponto de entrada de cada tarefa nos processos da rodada."""
    return _play_future(plan, index, required(_process_cancel))


def _run_in_processes(
    plan: RoundPlan,
    cancel: Event,
    on_future: Callable[[int, FutureOutcome], None] | None,
    processes: int,
) -> list[FutureOutcome]:
    """
    Reparte os futuros entre os processos. O cancelamento do pai chega aos processos
    por um evento compartilhado, e cada um para e apaga o rascunho que tem em andamento;
    o resultado sai ordenado pelas sementes, igual ao de um processo só.
    """
    context = multiprocessing.get_context("spawn")
    stop = context.Event()
    # O banco que o pai usa (inclusive o embarcado) é o dos processos
    database_url = resolve_database_url()
    outcomes: dict[int, FutureOutcome] = {}
    pool = ProcessPoolExecutor(
        max_workers=min(processes, plan.future_count),
        mp_context=context,
        initializer=init_round_process,
        initargs=(database_url, stop),
    )
    try:
        pending: dict[Future[FutureOutcome], int] = {
            pool.submit(play_in_process, plan, index): index
            for index in range(plan.future_count)
        }
        while pending:
            done, _ = wait(
                pending, timeout=CANCEL_POLL_SECONDS, return_when=FIRST_COMPLETED
            )
            if cancel.is_set():
                raise RoundCancelledError
            for finished in done:
                outcomes[pending.pop(finished)] = outcome = finished.result()
                if on_future is not None:
                    on_future(len(outcomes), outcome)
    finally:
        stop.set()
        pool.shutdown(wait=True, cancel_futures=True)
    return [outcomes[index] for index in sorted(outcomes)]


def _play(
    plan: RoundPlan,
    group: list[Seat],
    in_memory: MemoryFuture,
    seed: int,
    cancel: Event | ProcessEvent,
) -> GroupOutcome:
    """Um futuro para um grupo: cria a partida de rascunho, joga até o fim, lê o patrimônio e apaga tudo."""
    config = BacktestConfigDTO(
        name=f"rf-{uuid4().hex[:16]}",
        start_date=plan.start_date,
        end_date=plan.end_date,
        starting_cash=plan.starting_cash,
        monthly_contribution=plan.monthly_contribution,
        price_impact=plan.price_impact,
        participants=[seat for seat, _ in group],
    )
    settings = backtest_config.settings_of(config, expansions=plan.expansions)
    simulation_id: int | None = None
    try:
        simulation_id = repository.simulation.create_simulation(
            settings, is_backtest=True, is_draft=True, random_seed=seed
        )
        keep_in_memory(simulation_id, in_memory)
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
    """Apaga a partida de rascunho e esquece o que ela deixou em memória, o futuro inclusive."""
    EventManager.drop_deferred(simulation_id)
    repository.simulation.delete(simulation_id)
    repository.economic.forget_version(simulation_id)
    repository.player.forget_simulation(simulation_id)
    forget_in_memory(simulation_id)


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


def geometric_mean_ratio_of(ratios: list[Decimal]) -> float:
    """
    A razão média que compõe os futuros: exp(média de ln(razão)), com cada razão no
    mínimo `RATIO_FLOOR`. Razões 4,0 e 0,25 dão 1,0 (a média simples daria 2,1): quatro
    vezes o CDI num futuro e um quarto dele em outro se anulam.
    """
    logs = [math.log(max(float(ratio), RATIO_FLOOR)) for ratio in ratios]
    return math.exp(math.fsum(logs) / len(logs))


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
