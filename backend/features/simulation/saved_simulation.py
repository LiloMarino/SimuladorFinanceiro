import threading
from datetime import date

from backend.core import repository
from backend.core.dto.simulation import (
    SavedSimulationDTO,
    SimulationResultDTO,
    SimulationSummaryDTO,
)
from backend.core.enum import SimulationStatus
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import next_business_day
from backend.features.statistics.report import build_overview_report
from backend.features.statistics.standing import result_of


def resume_point(simulation_id: int) -> date | None:
    """
    Último dia que a simulação gravou, evento ou snapshot. A retomada parte do dia
    útil seguinte: um dia sem evento nem snapshot não mudou nada persistido.
    """
    last_dates = [
        d
        for d in (
            repository.event.get_last_event_date(simulation_id),
            repository.snapshot.get_last_snapshot_date(simulation_id),
        )
        if d is not None
    ]
    return max(last_dates) if last_dates else None


def is_finished(end_date: date, resume_from: date | None) -> bool:
    """Terminou quando o próximo pregão a simular já passa da data final."""
    return resume_from is not None and next_business_day(resume_from) > end_date


def compute_result(simulation_id: int) -> SimulationResultDTO:
    """O reconstrutor: refaz o ranking da simulação pelos snapshots gravados."""
    return result_of(build_overview_report([simulation_id]))


def saved_result(simulation_id: int) -> tuple[date | None, SimulationResultDTO]:
    """
    O último dia gravado e a classificação nele. A linha é gravada no pregão, junto dos
    snapshots do dia, e o dia dela é o ponto de retomada; a partida sem linha (criada
    antes da tabela) a ganha do reconstrutor.
    """
    stored = repository.simulation.get_result(simulation_id)
    if stored is not None:
        return stored
    resume_from = resume_point(simulation_id)
    return resume_from, _compute_and_store(simulation_id, resume_from)


def store_result(simulation_id: int) -> None:
    """Garante a linha da partida que acabou de sair do ar: a que ela gravou no pregão, ou a do reconstrutor."""
    saved_result(simulation_id)


def _stored_result(
    simulation_id: int, resume_from: date | None
) -> SimulationResultDTO | None:
    stored = repository.simulation.get_result(simulation_id)
    return stored[1] if stored is not None and stored[0] == resume_from else None


class _Recalculation:
    """Um recálculo em andamento: quem chega ao mesmo ponto espera e usa o resultado dele."""

    def __init__(self, resume_from: date | None) -> None:
        self.resume_from = resume_from
        self.done = threading.Event()
        self.result: SimulationResultDTO | None = None


_recalculations: dict[int, _Recalculation] = {}
_recalculations_lock = threading.Lock()


def _compute_and_store(
    simulation_id: int, resume_from: date | None
) -> SimulationResultDTO:
    """
    Uma simulação tem um recálculo por vez em cada ponto de parada; as chamadas
    simultâneas esperam o primeiro e devolvem o resultado dele.
    """
    with _recalculations_lock:
        waiting_for = _recalculations.get(simulation_id)
        if waiting_for is not None and waiting_for.resume_from != resume_from:
            waiting_for = None
        running = _Recalculation(resume_from)
        if waiting_for is None:
            _recalculations[simulation_id] = running

    if waiting_for is not None:
        waiting_for.done.wait()
        # O dono que falhou não deixa resultado: quem esperou refaz
        return waiting_for.result or _compute_and_store(simulation_id, resume_from)

    try:
        # O recálculo que acabou entre a leitura do guardado e a posse já gravou
        stored = _stored_result(simulation_id, resume_from)
        result = stored or compute_result(simulation_id)
        if stored is None and (
            SimulationManager.find_active_simulation_id() != simulation_id
        ):
            repository.simulation.save_result(simulation_id, resume_from, result)
        running.result = result
        return result
    finally:
        with _recalculations_lock:
            if _recalculations.get(simulation_id) is running:
                del _recalculations[simulation_id]
        running.done.set()


def describe(
    summary: SimulationSummaryDTO,
    nickname: str | None,
    room_overflow: list[str],
    stored: tuple[date | None, SimulationResultDTO] | None = None,
) -> SavedSimulationDTO:
    """Simulação salva como a lista mostra: onde parou, quantos jogaram, quem venceu,
    em que colocação `nickname` ficou e quem da sala não cabe nela. `stored` é a linha já lida (a lista lê todas de uma vez). Em equipes, vence e
    ranqueia a equipe: o vencedor é o nome dela e a colocação é a da equipe de `nickname`."""
    resume_from, result = stored or saved_result(summary.id)
    finished = (
        is_finished(summary.end_date, resume_from)
        or result.leader_reached_goal
        or result.last_standing
    )

    return SavedSimulationDTO(
        **summary.model_dump(),
        resume_from=resume_from,
        status=SimulationStatus.FINISHED if finished else SimulationStatus.PAUSED,
        players_count=result.players_count,
        winner_nickname=result.leader_name if finished else None,
        leader_nickname=result.leader_name,
        my_position=result.positions.get(nickname) if nickname else None,
        room_overflow=room_overflow,
    )
