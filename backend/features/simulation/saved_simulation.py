import threading
from datetime import date

from backend.core import repository
from backend.core.dto.simulation import (
    SavedSimulationDTO,
    SimulationResultDTO,
    SimulationSummaryDTO,
)
from backend.core.dto.statistics_report import OverviewReportDTO
from backend.core.enum import GameType, SimulationStatus
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.teams import team_name
from backend.core.utils import next_business_day
from backend.features.statistics.report import build_overview_report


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


def leader_reached_goal(overview: OverviewReportDTO) -> bool:
    """Fora da Clássica, o valor do líder é a fração da meta: 1 é ter chegado."""
    if not overview.game_type.has_goal:
        return False
    leaders = overview.teams or overview.players
    value = leaders[0].criterion_value if leaders else None
    return value is not None and value >= 1


def compute_result(simulation_id: int) -> SimulationResultDTO:
    """Refaz o ranking da simulação pelos snapshots gravados."""
    overview = build_overview_report([simulation_id])
    players = overview.players
    if overview.game_type is GameType.POLITICAL:
        return _political_result(overview)
    if overview.teams:
        first = overview.teams[0]
        leader = first.name or team_name(first.team, overview.team_naming)
        team_position = {t.team: t.position for t in overview.teams}
        positions = {
            p.player_nickname: team_position[p.team]
            for p in players
            if p.team in team_position
        }
    else:
        leader = players[0].player_nickname if players else None
        positions = {p.player_nickname: p.position for p in players}
    survivor = overview.survivor_nickname
    return SimulationResultDTO(
        leader_reached_goal=leader_reached_goal(overview),
        players_count=len(players),
        leader_name=survivor or leader,
        positions=positions,
        last_standing=survivor is not None,
    )


def _political_result(overview: OverviewReportDTO) -> SimulationResultDTO:
    """Vence o partido com mais capital político; quem está fora de partido fica sem colocação."""
    parties = overview.parties
    return SimulationResultDTO(
        leader_reached_goal=False,
        players_count=len(overview.players),
        leader_name=parties[0].name if parties else None,
        positions={
            member: party.position for party in parties for member in party.members
        },
    )


def saved_result(simulation_id: int, resume_from: date | None) -> SimulationResultDTO:
    """
    O ranking até `resume_from`. O guardado vale enquanto a simulação não grava um
    dia novo; a que está rodando agora muda a cada pregão e não é guardada.
    """
    return _stored_result(simulation_id, resume_from) or _compute_and_store(
        simulation_id, resume_from
    )


def store_result(simulation_id: int) -> None:
    """
    Grava o ranking no ponto em que a simulação parou, para a lista abrir sem
    recalcular. A simulação já saiu de `SimulationManager`: a ativa não é guardada.
    """
    _compute_and_store(simulation_id, resume_point(simulation_id))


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
    summary: SimulationSummaryDTO, nickname: str | None, room_overflow: list[str]
) -> SavedSimulationDTO:
    """Simulação salva como a lista mostra: onde parou, quantos jogaram, quem venceu,
    em que colocação `nickname` ficou e quem da sala não cabe nela. Em equipes, vence e
    ranqueia a equipe: o vencedor é o nome dela e a colocação é a da equipe de `nickname`."""
    resume_from = resume_point(summary.id)
    result = saved_result(summary.id, resume_from)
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
