from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from backend.core.dto.monte_carlo import (
    MonteCarloConfigDTO,
    MonteCarloRunDTO,
    MonteCarloSetupDTO,
    MonteCarloStatusDTO,
)
from backend.core.enum import Permission
from backend.features.backtest import monte_carlo_service as service
from backend.routes.dependencies.auth import requires
from backend.routes.tags import ApiTag

monte_carlo_router = APIRouter(prefix="/api/monte-carlo", tags=[ApiTag.MONTE_CARLO])


@monte_carlo_router.get(
    "/setup",
    response_model=MonteCarloSetupDTO,
    summary="Preparar a tela de muitos futuros",
    description="Até quantos anos cada futuro pode durar, o nome sugerido, os limites de futuros e de participantes, os núcleos e a memória do computador com a conta de memória de cada processo, e a configuração inicial: a da rodada salva `from` (rodar de novo) ou a da última rodada iniciada, concluída ou cancelada. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def get_setup(from_id: Annotated[int | None, Query(alias="from")] = None):
    return service.setup(from_id)


@monte_carlo_router.get(
    "/status",
    response_model=MonteCarloStatusDTO,
    summary="Andamento da rodada de futuros",
    description="O andamento da rodada em curso, ou vazio quando não há rodada. A tela lê isto ao abrir e quando a conexão volta; entre uma leitura e outra, vive dos avisos. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def get_status():
    return service.status()


@monte_carlo_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=MonteCarloStatusDTO,
    summary="Iniciar uma rodada de muitos futuros",
    description="Roda as estratégias escolhidas, uma partida por futuro, ao lado do 100% CDI. Recusa com 409 se já há partida, backtest ou rodada, e com 422 se os anos, os participantes, os parâmetros ou os processos (de 1 aos núcleos do computador; sem eles, o automático) não valem. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def start_round(payload: MonteCarloConfigDTO):
    return service.start(payload)


@monte_carlo_router.post(
    "/cancel",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a rodada de futuros",
    description="Para a rodada em andamento sem salvar nada e apaga a partida em curso. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def cancel_round():
    service.cancel()


@monte_carlo_router.get(
    "/runs",
    response_model=list[MonteCarloRunDTO],
    summary="Listar as rodadas salvas",
    description="As rodadas de muitos futuros concluídas, da mais recente para a mais antiga. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def list_runs():
    return service.list_runs()


@monte_carlo_router.get(
    "/runs/{run_id}",
    response_model=MonteCarloRunDTO,
    summary="Abrir uma rodada salva",
    description="A configuração e o consolidado de uma rodada salva. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def get_run(run_id: int):
    return service.get_run(run_id)


@monte_carlo_router.delete(
    "/runs/{run_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Apagar uma rodada salva",
    description="Remove a rodada da lista. Apenas o host pode executar.",
    dependencies=[Depends(requires(Permission.BACKTEST))],
)
def delete_run(run_id: int):
    service.delete_run(run_id)
