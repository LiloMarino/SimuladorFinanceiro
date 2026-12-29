from typing import Annotated

from fastapi import APIRouter, Query, status

from backend.core import repository
from backend.core.dto.strategy import (
    MyStrategyDTO,
    SetStrategyRequestDTO,
    SignalDTO,
    SignalRequestDTO,
    StrategyInfoDTO,
    StrategyLogPageDTO,
    StrategyViewDTO,
    StrategyViewRequestDTO,
)
from backend.core.repository.strategy import LogFilter
from backend.features.simulation.strategy_preview_kinds import (
    STRATEGY_SIGNAL,
    STRATEGY_VIEW,
    signal_subject,
)
from backend.routes.dependencies import (
    ActiveSimulation,
    CurrentPlayer,
    CurrentUser,
)
from backend.routes.tags import ApiTag

strategy_router = APIRouter(prefix="/api/strategies", tags=[ApiTag.STRATEGIES])


@strategy_router.get(
    "",
    response_model=list[StrategyInfoDTO],
    summary="Listar as estratégias",
    description="Retorna as estratégias do app, com a regra, os parâmetros, a faixa de cada um e o padrão calculado para a partida. Com `fund`, só as que operam a carteira de uma gestora (sem Cotas de gestoras).",
)
def list_strategies(
    simulation: ActiveSimulation, fund: Annotated[bool, Query()] = False
):
    return simulation.get_strategies(for_fund=fund)


@strategy_router.get(
    "/me",
    response_model=MyStrategyDTO,
    summary="Obter a minha estratégia",
    description="Retorna a estratégia que o jogador deixou ligada (ou nenhuma, no modo manual), o erro que o devolveu ao manual e o painel desde que ligou.",
)
def get_my_strategy(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_my_strategy(player)


@strategy_router.put(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Ligar, ajustar ou desligar a estratégia",
    description="Liga a estratégia com os parâmetros, troca por outra, ajusta os parâmetros ou, sem chave, volta ao manual. Ligar, trocar e desligar cancelam as ordens abertas do jogador. Os parâmetros aceitos ficam salvos no perfil e abrem o formulário da estratégia nas próximas partidas.",
)
def set_my_strategy(
    simulation: ActiveSimulation,
    user: CurrentUser,
    player: CurrentPlayer,
    payload: SetStrategyRequestDTO,
):
    simulation.set_my_strategy(player, payload.key, payload.params)
    if payload.key is not None:
        repository.settings.set_strategy_params(user.id, payload.key, payload.params)


@strategy_router.post(
    "/me/error-seen",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Marcar o erro como visto",
    description="Registra que o jogador viu o erro que desligou a estratégia, para o aviso do menu sair.",
)
def mark_error_seen(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.mark_strategy_error_seen(player)


@strategy_router.post(
    "/{key}/signal",
    response_model=SignalDTO,
    summary="Calcular o sinal de uma estratégia",
    description="Valida os parâmetros e devolve as linhas e os marcadores que a estratégia desenha no ativo, sem salvar nada.",
)
def get_signal(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    key: str,
    payload: SignalRequestDTO,
):
    return simulation.watch_preview(
        STRATEGY_SIGNAL,
        player,
        signal_subject(key, payload.ticker, payload.saved),
        (key, payload.params, payload.ticker),
    )


@strategy_router.post(
    "/{key}/view",
    response_model=StrategyViewDTO,
    summary="Calcular o ranking ou a alocação de uma estratégia",
    description="Valida os parâmetros e devolve o ranking ou a alocação da estratégia sobre a carteira do jogador de hoje, sem salvar nem executar nada.",
)
def get_view(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    key: str,
    payload: StrategyViewRequestDTO,
):
    return simulation.watch_preview(STRATEGY_VIEW, player, key, (key, payload.params))


@strategy_router.get(
    "/me/log",
    response_model=StrategyLogPageDTO,
    summary="Listar o registro da estratégia",
    description="Retorna, da mais recente para a mais antiga, as ordens enviadas pela estratégia e as mudanças de modo do jogador. Com `before`, devolve as linhas mais antigas que a linha de id `before`.",
)
def get_strategy_log(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    kind: Annotated[LogFilter, Query()] = "all",
    before: Annotated[int | None, Query(ge=1)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return simulation.get_strategy_log(player, kind, before, limit)
