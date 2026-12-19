"""A rodada de muitos futuros como a tela a usa: início, andamento, cancelamento e a lista das rodadas salvas."""

import logging
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime

from backend.core import repository
from backend.core.dto.monte_carlo import (
    MAX_FUTURES,
    MAX_ROUND_PARTICIPANTS,
    MIN_FUTURES,
    MonteCarloConfigDTO,
    MonteCarloEndedEventDTO,
    MonteCarloProgressDTO,
    MonteCarloRunDTO,
    MonteCarloSetupDTO,
    MonteCarloStatusDTO,
    MonteCarloSummaryDTO,
)
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.runtime.realtime import notify
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.backtest import monte_carlo
from backend.features.backtest.monte_carlo import FutureOutcome, RoundCancelledError

logger = logging.getLogger(__name__)

DEFAULT_NAME = "Muitos futuros"
# O consolidado parcial pede ao menos três futuros prontos: pior, do meio e melhor são futuros diferentes
MIN_PARTIAL_FUTURES = 3
# Segundos entre dois avisos de progresso, que carregam o consolidado refeito
PARTIAL_INTERVAL = 1.0


class _Round:
    """A rodada que corre: a configuração, o relógio, os futuros prontos e o consolidado parcial deles."""

    def __init__(
        self,
        config: MonteCarloConfigDTO,
        plan: monte_carlo.RoundPlan,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.config = config
        self.cancel = threading.Event()
        self._plan = plan
        self._clock = clock
        self._started_at = clock()
        self._lock = threading.Lock()
        self._outcomes: list[FutureOutcome] = []
        self._partial: list[MonteCarloSummaryDTO] | None = None
        self._last_notice: float | None = None

    def finished(self, _done: int, outcome: FutureOutcome) -> None:
        """Guarda o futuro pronto; o aviso sai a cada PARTIAL_INTERVAL e leva o consolidado de todos os futuros prontos até ali."""
        with self._lock:
            self._outcomes.append(outcome)
            now = self._clock()
            if (
                self._last_notice is not None
                and now - self._last_notice < PARTIAL_INTERVAL
            ):
                return
            self._last_notice = now
            ready = list(self._outcomes)
        # Abaixo do mínimo faltam o pior, o do meio e o melhor futuro: a tabela espera
        partial = (
            monte_carlo.consolidate(self._plan, ready)
            if len(ready) >= MIN_PARTIAL_FUTURES
            else None
        )
        with self._lock:
            self._partial = partial
        notify("monte_carlo_progress", self.progress().to_json())

    def progress(self) -> MonteCarloProgressDTO:
        with self._lock:
            done = len(self._outcomes)
            partial = self._partial
        elapsed = self._clock() - self._started_at
        return MonteCarloProgressDTO(
            name=self.config.name,
            years=self.config.years,
            future_count=self.config.future_count,
            new_futures=self.config.new_futures,
            done_futures=done,
            elapsed_seconds=elapsed,
            seconds_left=(
                elapsed / done * (self.config.future_count - done) if done else None
            ),
            cancelling=self.cancel.is_set(),
            partial=partial,
        )


_lock = threading.Lock()
_current: _Round | None = None
# A configuração da última rodada iniciada, concluída, cancelada ou com erro: o formulário abre com ela
_last_config: MonteCarloConfigDTO | None = None


def _config_of_run(run: MonteCarloRunDTO) -> MonteCarloConfigDTO:
    """A configuração de uma rodada salva, como o formulário a pede para rodar de novo."""
    return MonteCarloConfigDTO(
        name=run.name,
        years=run.years,
        future_count=run.future_count,
        new_futures=run.new_futures,
        starting_cash=run.starting_cash,
        monthly_contribution=run.monthly_contribution,
        price_impact=run.price_impact,
        participants=run.participants,
    )


def setup(from_id: int | None = None) -> MonteCarloSetupDTO:
    """Os limites da tela e a configuração de partida: a da rodada salva `from_id` ou, sem ela, a da última rodada iniciada."""
    if from_id is None:
        with _lock:
            config = _last_config
    else:
        config = _config_of_run(get_run(from_id))
    return MonteCarloSetupDTO(
        max_years=monte_carlo.max_years(),
        suggested_name=DEFAULT_NAME,
        min_futures=MIN_FUTURES,
        max_futures=MAX_FUTURES,
        max_participants=MAX_ROUND_PARTICIPANTS,
        cores=monte_carlo.core_count(),
        auto_processes=monte_carlo.auto_processes(),
        total_memory_mb=monte_carlo.total_memory_mb(),
        process_memory_base_mb=monte_carlo.PROCESS_MEMORY_BASE_MB,
        process_memory_per_year_mb=monte_carlo.PROCESS_MEMORY_PER_YEAR_MB,
        process_memory_per_strategy_year_mb=monte_carlo.PROCESS_MEMORY_PER_STRATEGY_YEAR_MB,
        config=config,
    )


def status() -> MonteCarloStatusDTO:
    """O andamento da rodada que corre; sem ela, vem vazio."""
    with _lock:
        current = _current
    if current is None:
        return MonteCarloStatusDTO(progress=None, participants=[])
    return MonteCarloStatusDTO(
        progress=current.progress(), participants=current.config.participants
    )


def start(config: MonteCarloConfigDTO) -> MonteCarloStatusDTO:
    """Valida a rodada, reserva o motor e a joga numa thread própria."""
    global _current, _last_config
    if not SimulationManager.reserve_engine():
        raise ConflictError(
            "Já há uma partida, um backtest ou uma rodada de futuros em andamento: espere ela acabar."
        )
    try:
        monte_carlo.check_processes(config.processes)
        seed_start = monte_carlo.seed_start_of(config.new_futures, config.future_count)
        plan = monte_carlo.build_plan(
            config.participants,
            years=config.years,
            seed_start=seed_start,
            future_count=config.future_count,
            price_impact=config.price_impact,
            starting_cash=config.starting_cash,
            monthly_contribution=config.monthly_contribution,
        )
        current = _Round(config, plan)
        with _lock:
            _current = current
            _last_config = config
        threading.Thread(
            target=_work, args=(current, plan), daemon=True, name="monte-carlo"
        ).start()
    except Exception:
        SimulationManager.release_engine()
        raise
    status_now = status()
    notify("monte_carlo_started", status_now.to_json())
    return status_now


def _work(current: _Round, plan: monte_carlo.RoundPlan) -> None:
    """Corre os futuros, grava a rodada e libera o motor; o aviso do fim sai com tudo já liberado."""
    global _current
    ended = MonteCarloEndedEventDTO(reason="error", run_id=None, message=None)
    try:
        outcomes = monte_carlo.run(
            plan,
            current.cancel,
            current.finished,
            monte_carlo.round_processes(plan.future_count, current.config.processes),
        )
        saved = repository.monte_carlo.save(
            current.config,
            plan.seed_start,
            monte_carlo.consolidate(plan, outcomes),
            datetime.now(UTC),
        )
        ended = MonteCarloEndedEventDTO(
            reason="completed", run_id=saved.id, message=None
        )
    except RoundCancelledError:
        ended = MonteCarloEndedEventDTO(reason="cancelled", run_id=None, message=None)
    except Exception as error:
        logger.exception("Falha na rodada de muitos futuros.")
        ended = MonteCarloEndedEventDTO(reason="error", run_id=None, message=str(error))
    finally:
        with _lock:
            _current = None
        SimulationManager.release_engine()
    notify("monte_carlo_ended", ended.to_json())


def cancel() -> None:
    """Pede o cancelamento: o futuro em andamento é parado e apagado, e a rodada não salva nada."""
    with _lock:
        current = _current
    if current is None:
        raise ConflictError("Não há rodada de futuros em andamento.")
    current.cancel.set()
    notify("monte_carlo_progress", current.progress().to_json())


def list_runs() -> list[MonteCarloRunDTO]:
    return repository.monte_carlo.list_runs()


def get_run(run_id: int) -> MonteCarloRunDTO:
    run = repository.monte_carlo.get(run_id)
    if run is None:
        raise NotFoundError("Rodada não encontrada.")
    return run


def delete_run(run_id: int) -> None:
    if not repository.monte_carlo.delete(run_id):
        raise NotFoundError("Rodada não encontrada.")
