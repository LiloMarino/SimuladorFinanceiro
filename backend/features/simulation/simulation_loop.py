from __future__ import annotations

import contextlib
import logging
import threading
import time
from collections.abc import Callable
from enum import Enum
from typing import TYPE_CHECKING, Literal

from backend.core.dto.backtest import BacktestEndedEventDTO
from backend.core.exceptions import NoActiveSimulationError
from backend.core.exceptions.http_exceptions import ServiceUnavailableError
from backend.core.metrics import ENGINE_DAY, metrics
from backend.core.profiling import engine_day
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.realtime.schemas import SimulationEndedEventDTO
from backend.features.simulation.saved_simulation import store_result

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

logger = logging.getLogger(__name__)

STOP_TIMEOUT = 5.0
# Segundos entre o fim de um dia e o começo do próximo, mesmo atrasado
MIN_DAY_GAP = 0.005


class SimulationState(Enum):
    STOPPED = "stopped"
    RUNNING = "running"


class SimulationLoopController:
    """
    Controlador de lifecycle do loop de simulação.

    Responsável por:
    - Gerenciar thread dedicada para executar a simulação
    - Controlar estados (STOPPED, RUNNING) de forma thread-safe
    - Implementar pausa/retomada da simulação
    - Encerrar gracefully ao receber stop ou atingir data final
    - Notificar eventos de início, fim e erros via realtime

    O encerramento tem um dono só, a thread do loop: todo fim da partida (natural,
    pelo host, por erro ou no shutdown) passa pelo `_release`, no `finally` de `_run`.
    """

    def __init__(self):
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        # Guarda só o estado do controlador e é sempre o último lock tomado: a rota
        # de velocidade chega aqui segurando o lock da partida.
        self._lock = threading.Lock()
        self._state = SimulationState.STOPPED
        # Fica aberto enquanto o loop corre; fecha com o motivo do fim já gravado em `last_reason`
        self.closed = threading.Event()
        self.closed.set()
        # Sem motivo, o loop foi parado por `stop`
        self.last_reason: Literal["completed", "error"] | None = None
        # O aviso de quem pediu o stop, que a thread dá com a partida já liberada
        self._on_stopped: Callable[[], None] | None = None

    def start(self) -> None:
        """Inicia uma nova simulação criando uma thread dedicada."""
        with self._lock:
            if self._state == SimulationState.RUNNING:
                logger.warning("Tentativa de start concorrente ignorada.")
                return

            try:
                SimulationManager.get_active_simulation()
            except NoActiveSimulationError:
                # Sobe para o FastAPI retornar resposta de erro
                logger.exception("Tentativa de start sem simulação ativa.")
                raise

            self._stop_event.clear()
            self._pause_event.clear()
            self.closed.clear()
            self.last_reason = None
            self._on_stopped = None
            self._thread = threading.Thread(
                target=self._run,
                daemon=True,
                name="simulation-loop",
            )
            self._state = SimulationState.RUNNING
            self._thread.start()
            logger.info("Simulação iniciada.")

    def pause(self):
        with self._lock:
            # Depois do stop o evento fica aberto, para a thread sair do wait e encerrar
            if self._stop_event.is_set():
                return
            logger.info("Simulação pausada.")
            self._pause_event.clear()

    def unpause(self):
        with self._lock:
            logger.info("Simulação retomada.")
            self._pause_event.set()

    def stop(self, on_stopped: Callable[[], None] | None = None) -> None:
        """
        Encerra a simulação em execução: sinaliza a thread e espera ela liberar a
        partida. Volta só com a simulação liberada.

        `on_stopped` roda na thread, depois de a partida ser liberada: o aviso aos
        jogadores sai mesmo quando a espera daqui passa do tempo.
        """
        with self._lock:
            if self._state == SimulationState.STOPPED or self._thread is None:
                raise ValueError("Nenhuma simulação está em execução.")

            if on_stopped is not None:
                self._on_stopped = on_stopped
            self._stop_event.set()
            self._pause_event.set()
            thread = self._thread

        logger.debug("Aguardando a thread da simulação encerrar.")
        thread.join(timeout=STOP_TIMEOUT)
        if thread.is_alive():
            # O estado segue RUNNING até a thread liberar: um stop seguinte espera de novo
            logger.warning("Thread não encerrou no timeout.")
            raise ServiceUnavailableError(
                "A partida ainda está fechando o pregão em andamento."
                " Tente encerrar de novo em instantes."
            )

    def _run(self):
        try:
            simulation = SimulationManager.get_active_simulation()
        except NoActiveSimulationError:
            logger.exception("Simulação não encontrada ao iniciar loop.")
            with self._lock:
                self._state = SimulationState.STOPPED
            return

        # O backtest corre sem pausa e sem espera entre os pregões
        backtest = SimulationManager.has_backtest()
        # Sem motivo, o fim veio do stop(), que trouxe o próprio aviso
        reason: Literal["completed", "error"] | None = None
        try:
            while not self._stop_event.is_set():
                speed = simulation.get_speed()

                # 🔸 PAUSE (speed == 0)
                if speed <= 0 and not backtest:
                    self._pause_event.wait()  # bloqueia até unpause ou stop
                    continue

                started = time.monotonic()
                try:
                    with simulation.lock:
                        # A pausa pode ter sido pedida desde a leitura acima.
                        # Confirmá-la e iniciar um dia usam o mesmo lock.
                        if self._stop_event.is_set() or (
                            simulation.get_speed() <= 0 and not backtest
                        ):
                            continue
                        if not backtest:
                            metrics.set_engine_speed(speed)
                        with metrics.measure("engine", ENGINE_DAY):
                            engine_day(simulation.next_tick)
                except StopIteration:
                    reason = "completed"
                    break

                if not backtest:
                    # Um dia a cada 1 / velocidade segundos, contando o próprio dia.
                    # A folga mínima é a janela em que as requisições da tela pegam
                    # o lock: ele não é justo e voltaria direto para o loop.
                    elapsed = time.monotonic() - started
                    time.sleep(max(1 / speed - elapsed, MIN_DAY_GAP))

        except Exception:
            logger.critical("Erro fatal no loop da simulação", exc_info=True)
            reason = "error"
        finally:
            self._release(simulation, reason, backtest)

    def _release(
        self,
        simulation: Simulation,
        reason: Literal["completed", "error"] | None,
        backtest: bool = False,
    ) -> None:
        """Fecha a partida e libera a simulação. Roda só na thread do loop."""
        try:
            # Ordem aberta não é persistida: a reserva de caixa dela volta antes do flush.
            # Depois de um erro a memória está à frente do banco, que desfez o pregão: quem
            # devolve as reservas gravadas é a retomada.
            if reason != "error":
                simulation.cancel_open_orders()
            # Operações feitas depois do último tick (ex.: com o jogo pausado) só viram
            # evento persistido no flush; a retomada parte do que estiver no banco.
            EventManager.flush()
            # Os eventos e os snapshots que o backtest guardou são gravados antes de a partida ser liberada
            if backtest:
                simulation.flush_backtest()
            # O fechamento lê a partida inteira: roda depois do último flush
            elif reason == "completed":
                simulation.end_match()
        except Exception:
            logger.critical("Erro ao fechar a partida", exc_info=True)
            reason = "error"
            # A fila é de todas as partidas: o que esta não gravou sai com ela
            EventManager.discard()
        finally:
            SimulationManager.clear_simulation()
            with self._lock:
                self._state = SimulationState.STOPPED
                self._thread = None
                on_stopped = self._on_stopped

        # O rascunho da rodada de muitos futuros não guarda classificação e a tela
        # não o vê como backtest: a rodada lê como ele acabou em `closed` e `last_reason`.
        if backtest and simulation.backtest and not simulation.backtest.announces:
            self.last_reason = reason
            self.closed.set()
            return

        # O ranking é gravado com a partida já fora do SimulationManager (que não guarda
        # a ativa) e antes do aviso: quem o recebe lê o resultado pronto.
        if reason == "completed":
            self._store_result(simulation.settings.id)

        # O loop já está parado quando o aviso sai: quem o recebe pode carregar outra
        # partida, e o start() a aceita.
        self.last_reason = reason
        self.closed.set()
        if reason is None:
            if on_stopped is not None:
                on_stopped()
        elif backtest:
            notify(
                "backtest_ended",
                BacktestEndedEventDTO(
                    reason=reason, simulation_id=simulation.settings.id
                ).to_json(),
            )
        else:
            notify(
                "simulation_ended",
                SimulationEndedEventDTO(
                    reason=reason, simulation_id=simulation.settings.id
                ).to_json(),
            )

    @staticmethod
    def _store_result(simulation_id: int) -> None:
        try:
            store_result(simulation_id)
        except Exception:
            logger.exception("Erro ao gravar o resultado da partida")

    def shutdown(self):
        try:
            with contextlib.suppress(ValueError):
                self.stop()
                logger.info("Simulação encerrada durante o shutdown.")
        except Exception:
            logger.exception("Erro durante shutdown")


# --------------------------------------------------
# 🌍 Instância global
# --------------------------------------------------
simulation_controller = SimulationLoopController()
