from decimal import Decimal

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.dto.dividends import PortfolioDividendsDTO
from backend.core.dto.patrimonial_history import PortfolioHistoryPointDTO
from backend.core.dto.portfolio import HeldTickersDTO, PortfolioDTO
from backend.core.dto.position import PositionDTO, PositionLendingRequestDTO
from backend.routes.dependencies import ActingClient, ActiveSimulation, ClientID
from backend.routes.tags import ApiTag

portfolio_router = APIRouter(prefix="/api/portfolio", tags=[ApiTag.PORTFOLIO])


class CashResponse(BaseModel):
    cash: Decimal


@portfolio_router.get(
    "",
    response_model=PortfolioDTO,
    summary="Obter portfólio",
    description="Retorna o portfólio atual do cliente com todas as posições, saldos, totais e rentabilidade já calculados.",
)
def get_portfolio(client_id: ActingClient, simulation: ActiveSimulation):
    """
    Retorna o portfólio da conta que opera: a do cliente, ou a da gestora do header X-Account.
    """
    portfolio_data = simulation.get_portfolio(client_id)
    return portfolio_data


@portfolio_router.get(
    "/held-tickers",
    response_model=HeldTickersDTO,
    summary="Ativos que o jogador tem",
    description=(
        "Os ativos de renda variável da conta pessoal, comprados ou vendidos a descoberto, "
        "sem montar a carteira."
    ),
)
def get_held_tickers(client_id: ClientID, simulation: ActiveSimulation):
    return simulation.get_held_tickers(client_id)


@portfolio_router.get(
    "/history",
    response_model=list[PortfolioHistoryPointDTO],
    summary="Obter histórico patrimonial",
    description="Retorna os snapshots mensais do patrimônio do cliente, em ordem cronológica.",
)
def get_patrimonial_history(client_id: ActingClient, simulation: ActiveSimulation):
    """
    Retorna o histórico patrimonial do cliente.
    """
    return simulation.get_patrimonial_history(client_id)


@portfolio_router.get(
    "/cash",
    response_model=CashResponse,
    summary="Obter saldo em caixa",
    description="Retorna o saldo de caixa (dinheiro disponível) do cliente.",
)
def get_cash(client_id: ActingClient, simulation: ActiveSimulation):
    """
    Retorna o saldo em caixa do cliente.
    """
    cash = simulation.get_cash(client_id)
    return CashResponse(cash=cash)


@portfolio_router.get(
    "/dividends",
    response_model=PortfolioDividendsDTO,
    summary="Proventos recebidos",
    description=(
        "Os proventos que o jogador recebeu na partida: o total, o dos 12 meses-calendário "
        "até hoje, a divisão por mês, por ano e por classe, e quem mais pagou."
    ),
)
def get_dividends(client_id: ActingClient, simulation: ActiveSimulation):
    return simulation.get_dividends(client_id)


@portfolio_router.put(
    "/positions/{ticker}/lending",
    response_model=PositionDTO,
    summary="Emprestar as ações de uma posição",
    description=(
        "Liga o empréstimo das ações da posição na conta pessoal ou pede a devolução. "
        "Emprestadas, as ações rendem o ganho de empréstimo da sala e ficam fora das vendas; "
        "a devolução pedida vale no pregão seguinte. Devolve a posição de agora."
    ),
)
def put_position_lending(
    client_id: ClientID,
    simulation: ActiveSimulation,
    ticker: str,
    data: PositionLendingRequestDTO,
):
    return simulation.set_position_lending(client_id, ticker, data.lent)


@portfolio_router.get(
    "/{ticker}",
    response_model=PositionDTO,
    summary="Obter posição de um ativo",
    description="Retorna as informações de posição (quantidade, preço médio, etc.) de um ativo específico no portfólio.",
)
def get_portfolio_ticker(
    client_id: ActingClient, simulation: ActiveSimulation, ticker: str
):
    """
    Retorna a posição de um ativo específico.
    """
    position = simulation.get_portfolio_ticker(client_id, ticker)
    return position
