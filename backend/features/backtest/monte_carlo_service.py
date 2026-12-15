"""A rodada de muitos futuros como a tela a usa: início, andamento, cancelamento e a lista das rodadas salvas."""

import logging
import threading
import time
from datetime import UTC, datetime

from backend.core import repository
from backend.core.database import get_engine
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
)
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.models.models import (
    EconomicIndicatorHistory,
    StockCorporateEvent,
    StockPriceHistory,
)
from backend.core.runtime.realtime import notify
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.backtest import monte_carlo
from backend.features.backtest.monte_carlo import FutureOutcome, RoundCancelledError

logger = logging.getLogger(__name__)

DEFAULT_NAME = "Muitos futuros"


def vacuum_series() -> float:
    """
    Devolve ao Postgres o espaço que a cópia das séries dos rascunhos ocupou e
    reatualiza as estatísticas das três tabelas; devolve os segundos gastos.
    """
    started = time.monotonic()
    with (
        get_engine()
        .connect()
        .execution_options(isolation_level="AUTOCOMMIT") as connection
    ):
        for model in (StockPriceHistory, EconomicIndicatorHistory, StockCorporateEvent):
            connection.exec_driver_sql(f"VACUUM (ANALYZE) {model.__tablename__}")
    return time.monotonic() - started


class _Round:
    """A rodada que corre: a configuração, o relógio e quantos futuros já acabaram."""

    def __init__(self, config: MonteCarloConfigDTO) -> None:
        self.config = config
        self.cancel = threading.Event()
        self._started_at = time.monotonic()
        self._lock = threading.Lock()
        self._done = 0

    def finished(self, done: int, _outcome: FutureOutcome) -> None:
        with self._lock:
            self._done = done
        notify("monte_carlo_progress", self.progress().to_json())

    def progress(self) -> MonteCarloProgressDTO:
        with self._lock:
            done = self._done
        elapsed = time.monotonic() - self._started_at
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
        )


_lock = threading.Lock()
_current: _Round | None = None


def setup() -> MonteCarloSetupDTO:
    return MonteCarloSetupDTO(
        max_years=monte_carlo.max_years(),
        suggested_name=DEFAULT_NAME,
        min_futures=MIN_FUTURES,
        max_futures=MAX_FUTURES,
        max_participants=MAX_ROUND_PARTICIPANTS,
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
    global _current
    if not SimulationManager.reserve_engine():
        raise ConflictError(
            "Já há uma partida, um backtest ou uma rodada de futuros em andamento: espere ela acabar."
        )
    try:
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
        current = _Round(config)
        with _lock:
            _current = current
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
            monte_carlo.round_processes(plan.future_count),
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
        try:
            logger.info("VACUUM das séries: %.1f s.", vacuum_series())
        except Exception:
            logger.exception("Falha no VACUUM das séries.")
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
