from fastapi import APIRouter

from backend.core.dto.pending import PendingDTO
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer
from backend.routes.tags import ApiTag

pending_router = APIRouter(prefix="/api/pending", tags=[ApiTag.PENDING])


@pending_router.get(
    "",
    response_model=list[PendingDTO],
    summary="Pendências do jogador",
    description="O que pede ação do jogador agora, das graves para as de aviso: parcela em atraso, caixa negativo ou curto, estratégia desligada por erro, risco de impeachment, convite de vice e campanha aberta sem filiação.",
)
def get_pending(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_pending(player)
