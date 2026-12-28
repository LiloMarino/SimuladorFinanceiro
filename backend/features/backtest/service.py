"""Início, parada e descarte do backtest, e o resultado de um backtest salvo."""

import logging
from datetime import date, timedelta
from uuid import uuid4

from backend import config as app_config
from backend.core import repository
from backend.core.dto.backtest import (
    BacktestConfigDTO,
    BacktestEndedEventDTO,
    BacktestFailureDTO,
    BacktestParticipantDTO,
    BacktestReferencePointDTO,
    BacktestResultDTO,
    BacktestStatusDTO,
)
from backend.core.dto.player import BotSeatDTO, PlayerDTO
from backend.core.dto.simulation import SimulationDTO, SimulationSettingsDTO
from backend.core.enum import PlayerKind, Profession, StrategyLogKind
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.indicators import ensure_indicator_coverage
from backend.core.player_colors import first_free_color
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import BotConfig
from backend.core.utils import next_business_day
from backend.features.backtest import config as backtest_config
from backend.features.backtest.fund_managers import FUND_MANAGERS, open_funds
from backend.features.backtest.progress import BacktestProgress
from backend.features.backtest.reference import references_from_contributions
from backend.features.backtest.state_companies import found_state_companies
from backend.features.simulation.saved_simulation import is_finished, resume_point
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.strategy.registry import get_strategy
from backend.features.strategy.runner import StrategyAccount, enabled_row

logger = logging.getLogger(__name__)


def start(config: BacktestConfigDTO) -> BacktestStatusDTO:
    """
    Grava e inicia o backtest. O molde é o início de uma partida (`SimulationLoader`)
    sem as partes da sala: os participantes são bots criados só para ele, e a sala,
    as cores dela e as últimas regras ficam como estão.
    """
    if SimulationManager.engine_busy():
        raise ConflictError(
            "Já há uma partida, um backtest ou uma rodada de futuros em andamento: espere ela acabar."
        )
    participants = backtest_config.resolve(config)
    settings = backtest_config.settings_of(config)
    ensure_indicator_coverage(settings.start_date)

    simulation_id = repository.simulation.create_simulation(settings, is_backtest=True)
    progress = prepare(simulation_id, settings, participants)
    status = progress.status()
    simulation_controller.start()
    notify("backtest_started", status.to_json())
    return status


def prepare(
    simulation_id: int,
    settings: SimulationSettingsDTO,
    participants: list[tuple[BacktestParticipantDTO, BotConfig]],
    *,
    announces: bool = True,
) -> BacktestProgress:
    """
    Põe a partida gravada pronta para o loop: bots, profissão, estratégias ligadas e a
    partida registrada no motor. O loop começa em `simulation_controller.start()`; a
    falha aqui apaga a partida gravada.

    Com Gestoras ligadas (a rodada de medição com expansões), os gestores bots sentam
    depois dos participantes, fundam as gestoras no primeiro pregão e ficam fora do
    resultado. Com Governo & Política ligado, a partida funda duas estatais no primeiro
    pregão.
    """
    try:
        # Os participantes são bots que só existem na partida do backtest: jogador sem conta
        seats = [
            BotSeatDTO(
                client_id=uuid4(),
                nickname=participant.nickname,
                color=participant.color,
                starting_cash=settings.starting_cash,
            )
            for participant, _ in participants
        ]
        if settings.funds_enabled:
            taken = {seat.color for seat in seats}
            for manager in FUND_MANAGERS:
                color = first_free_color(taken)
                taken.add(color)
                seats.append(
                    BotSeatDTO(
                        client_id=uuid4(),
                        nickname=manager.nickname,
                        color=color,
                        starting_cash=settings.starting_cash,
                    )
                )
        repository.player.open(
            simulation_id,
            {},
            settings.start_date,
            settings.starting_cash,
            bots=seats,
        )
        bots = [
            p
            for p in repository.player.participants(simulation_id)
            if p.kind is PlayerKind.BOT
        ]
        # As cadeiras dos participantes vêm primeiro; as dos gestores, se há, ficam por último
        seated = bots[: len(participants)]
        managers = bots[len(participants) :]
        repository.profession.open(
            simulation_id,
            {bot.id: Profession.CLT for bot in bots},
            settings.start_date,
        )

        SimulationManager.clear_simulation()
        SimulationManager.set_simulation_id(
            simulation_id, bots={bot.client_id: bot for bot in bots}
        )
        progress = BacktestProgress(
            simulation_id=simulation_id,
            name=settings.name,
            host_nickname=app_config.toml.host.nickname,
            start_date=settings.start_date,
            end_date=settings.end_date,
            starting_cash=settings.starting_cash,
            total_days=backtest_config.trading_days(
                settings.start_date, settings.end_date
            ),
            participants=[p for p, _ in participants],
            player_ids=[bot.id for bot in seated],
            announces=announces,
        )
        # Cada participante joga a estratégia dele desde o primeiro pregão que corre:
        # a linha de modo está gravada antes do construtor, que a retoma e já roda o primeiro pregão
        _enable_strategies(simulation_id, settings.start_date, seated, participants)
        sim = Simulation(
            SimulationDTO(id=simulation_id, **settings.model_dump()),
            random_seed=repository.simulation.get_random_seed(simulation_id),
            backtest=progress,
        )
        SimulationManager.register_simulation(sim, backtest=True)
        if settings.funds_enabled:
            open_funds(sim, managers)
        if settings.government_enabled:
            found_state_companies(sim)
    except Exception:
        logger.exception(
            "Falha ao preparar o backtest; a partida gravada é descartada."
        )
        SimulationManager.clear_simulation()
        EventManager.drop_deferred(simulation_id)
        repository.simulation.delete(simulation_id)
        raise
    return progress


def _enable_strategies(
    simulation_id: int,
    start_date: date,
    bots: list[PlayerDTO],
    participants: list[tuple[BacktestParticipantDTO, BotConfig]],
) -> None:
    """
    Grava a linha "ligou" de cada bot, datada no primeiro pregão que corre. Os parâmetros
    já vêm completos e validados de `backtest_config.resolve`.
    """
    first_day = next_business_day(start_date - timedelta(days=1))
    for bot, (_, bot_config) in zip(bots, participants, strict=True):
        EventManager.push_event(
            enabled_row(
                simulation_id,
                StrategyAccount(bot.id, bot.client_id, nickname=bot.nickname),
                get_strategy(bot_config.strategy_key),
                bot_config.params,
                first_day,
            )
        )
    EventManager.flush()


def status() -> BacktestStatusDTO:
    """O andamento do backtest que roda; sem ele, o andamento vem vazio. A partida de rascunho de uma rodada de futuros tem tela própria e não aparece aqui."""
    backtest = (
        SimulationManager.get_active_simulation().backtest
        if SimulationManager.has_backtest()
        else None
    )
    if backtest is None or not backtest.announces:
        return BacktestStatusDTO(progress=None, participants=[], points=[], failures=[])
    return backtest.status()


def _end(reason: str) -> int:
    """Para o loop, que grava o lote pendente e libera o motor, e avisa a sala."""
    if not SimulationManager.has_backtest():
        raise ConflictError("Não há backtest em andamento.")
    simulation_id = SimulationManager.get_active_simulation_id()
    try:
        simulation_controller.stop(
            lambda: notify(
                "backtest_ended",
                BacktestEndedEventDTO(
                    reason=reason, simulation_id=simulation_id
                ).to_json(),
            )
        )
    except ValueError:
        # O backtest acabou sozinho entre a conferência e a parada
        raise ConflictError("Não há backtest em andamento.") from None
    return simulation_id


def stop() -> int:
    """Para o backtest e o deixa salvo até onde chegou; devolve o id dele."""
    return _end("stopped")


def discard() -> None:
    """Para o backtest e apaga o que ele gravou."""
    repository.simulation.delete(_end("discarded"))


def result(simulation_id: int) -> BacktestResultDTO:
    """O backtest salvo: a configuração, onde parou e a série de referência do relatório."""
    config = backtest_config.config_of(simulation_id)
    summary = repository.simulation.get_simulation(simulation_id)
    if summary is None:
        raise NotFoundError("Backtest não encontrado.")

    contributions = repository.snapshot.contributions(simulation_id)
    references = references_from_contributions(summary.starting_cash, contributions)
    resumed = resume_point(simulation_id)

    nicknames = {
        user.id: user.nickname for user in repository.player.participants(simulation_id)
    }
    failures = [
        BacktestFailureDTO(
            nickname=nicknames.get(row.player_id, ""),
            day=row.event_date,
            message=row.reason or "",
        )
        for row in repository.strategy.mode_rows(simulation_id)
        if row.kind is StrategyLogKind.ERROR
    ]
    return BacktestResultDTO(
        simulation_id=simulation_id,
        config=config,
        stopped_on=resumed,
        finished=is_finished(summary.end_date, resumed),
        total_days=backtest_config.trading_days(summary.start_date, summary.end_date),
        done_days=len(contributions),
        references=[
            BacktestReferencePointDTO(
                day=point.day,
                contributed=point.contributed,
                cdi=point.cdi,
                ibov=point.ibov,
            )
            for point in references
        ],
        failures=failures,
    )
