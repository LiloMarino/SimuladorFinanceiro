from fastapi import APIRouter

from backend.core import repository
from backend.core.dto.chart import ChartDrawingsDTO, IbovespaPointDTO
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.runtime.user_manager import UserManager
from backend.features.simulation.ibovespa import ibovespa_until
from backend.routes.dependencies import ActiveSimulation, ClientID
from backend.routes.tags import ApiTag

chart_router = APIRouter(prefix="/api", tags=[ApiTag.CHART])


def _stock_id_of(simulation_id: int, asset: str) -> int:
    """O id do ativo da partida; o ticker que não é ativo dela responde 404."""
    stock_id = repository.chart_drawings.stock_id_of(simulation_id, asset)
    if stock_id is None:
        raise NotFoundError(f"Ativo '{asset}' não encontrado.")
    return stock_id


@chart_router.get(
    "/variable-income/{asset}/drawings",
    response_model=ChartDrawingsDTO,
    summary="Desenhos do gráfico de um ativo",
    description="Os desenhos que o jogador fez no gráfico em tela cheia do ativo, nesta partida, na ordem em que foram feitos. Cada ponto traz a data do pregão e o preço.",
)
def get_chart_drawings(client_id: ClientID, simulation: ActiveSimulation, asset: str):
    return repository.chart_drawings.of_stock(
        simulation.settings.id,
        UserManager.get_player_id(client_id),
        _stock_id_of(simulation.settings.id, asset),
    )


@chart_router.put(
    "/variable-income/{asset}/drawings",
    response_model=ChartDrawingsDTO,
    summary="Salvar os desenhos do gráfico de um ativo",
    description="A lista enviada passa a ser a do jogador no ativo nesta partida: o que não está nela é apagado.",
)
def put_chart_drawings(
    client_id: ClientID,
    simulation: ActiveSimulation,
    asset: str,
    payload: ChartDrawingsDTO,
):
    repository.chart_drawings.replace(
        simulation.settings.id,
        UserManager.get_player_id(client_id),
        _stock_id_of(simulation.settings.id, asset),
        payload,
    )
    return payload


@chart_router.get(
    "/market/ibovespa",
    response_model=list[IbovespaPointDTO],
    summary="Série diária do Ibovespa",
    description="O fechamento do Ibovespa em cada pregão, do começo da série até a data atual da partida. A comparação do gráfico do ativo usa essa série.",
)
def get_ibovespa(simulation: ActiveSimulation):
    return ibovespa_until(simulation.settings.id, simulation.get_current_date())
