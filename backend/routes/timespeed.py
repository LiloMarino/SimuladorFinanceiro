from datetime import date
from decimal import Decimal

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.enum import PauseReason
from backend.core.runtime.realtime import notify
from backend.features.realtime.schemas import SpeedUpdateEventDTO
from backend.features.simulation.simulation_loop import simulation_controller
from backend.routes.dependencies import ActiveSimulation, ClientID, CurrentPlayer
from backend.routes.tags import ApiTag

timespeed_router = APIRouter(prefix="/api", tags=[ApiTag.MATCH_PACE])


class SetSpeedRequest(BaseModel):
    speed: int = 0


class SetSpeedResponse(BaseModel):
    speed: int


class SimulationStateResponse(BaseModel):
    current_date: date
    speed: int
    pause_reason: PauseReason | None
    cash: Decimal


@timespeed_router.post(
    "/set-speed",
    response_model=SetSpeedResponse,
    summary="Definir velocidade da simulação",
    description="Ajusta a velocidade de execução da simulação (0 para pausar, valores maiores para acelerar). Só quem joga a partida.",
)
def set_speed(
    simulation: ActiveSimulation, payload: SetSpeedRequest, _player: CurrentPlayer
):
    """
    Define a velocidade de simulação.
    """
    with simulation.lock:
        speed = payload.speed
        simulation.set_speed(speed)
        speed = simulation.get_speed()
        if speed <= 0:
            simulation_controller.pause()
        else:
            simulation_controller.unpause()

        # Só confirma a pausa depois de terminar o dia em andamento.
        notify(
            "speed_update",
            SpeedUpdateEventDTO(
                speed=speed, pause_reason=simulation.get_pause_reason()
            ).to_json(),
        )
    return SetSpeedResponse(speed=speed)


@timespeed_router.get(
    "/get-simulation-state",
    response_model=SimulationStateResponse,
    summary="Obter estado da simulação",
    description="Retorna o estado atual da simulação incluindo data, velocidade e saldo do cliente.",
)
def get_simulation_state(client_id: ClientID, simulation: ActiveSimulation):
    """
    Retorna o estado atual da simulação.
    """
    with simulation.lock:
        current_date = simulation.get_current_date()
        speed = simulation.get_speed()
        pause_reason = simulation.get_pause_reason()
        cash = simulation.get_cash(client_id)
    return SimulationStateResponse(
        current_date=current_date,
        speed=speed,
        pause_reason=pause_reason,
        cash=cash,
    )
