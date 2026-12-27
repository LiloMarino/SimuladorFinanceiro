"""Rotas das debêntures: as ofertas do dia, a carteira e os créditos de quem consulta, a
compra, a venda antes do vencimento e a nota de risco das empresas da bolsa.

A venda do crédito de um calote está declarada antes do servidor: responde 501."""

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query, status

from backend.core.dto.debenture import (
    DebentureAmountRequest,
    DebentureMarketDTO,
    DebentureQuoteDTO,
    DebentureSalePreviewDTO,
    StockGradeDTO,
)
from backend.core.exceptions.http_exceptions import NotImplementedYetError
from backend.routes.dependencies import (
    ActingClient,
    ActiveSimulation,
    CurrentPlayer,
)
from backend.routes.error import ErrorResponse
from backend.routes.tags import ApiTag

debentures_router = APIRouter(prefix="/api/debentures", tags=[ApiTag.DEBENTURES])

AssetUuid = Annotated[UUID, Path(description="Identificador da debênture")]
ClaimId = Annotated[int, Path(description="Identificador do crédito do calote")]
QueryAmount = Annotated[
    Decimal, Query(gt=0, decimal_places=2, description="Valor em reais")
]


@debentures_router.get(
    "",
    response_model=DebentureMarketDTO,
    summary="Ver o mercado de debêntures",
    description="As debêntures à venda no dia, as que quem consulta tem na carteira, com o valor na curva e o preço do dia, e os créditos dos calotes.",
)
def get_debentures(simulation: ActiveSimulation, client_id: ActingClient):
    return simulation.get_debentures(client_id)


@debentures_router.get(
    "/{asset_uuid}/projection",
    response_model=DebentureQuoteDTO,
    summary="Simular uma aplicação em debênture",
    description="O que a aplicação rende se levada ao vencimento: o bruto, o imposto de renda e o líquido. Não altera nada.",
)
def project_debenture(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    asset_uuid: AssetUuid,
    amount: QueryAmount,
):
    return simulation.quote_debenture(asset_uuid, amount)


@debentures_router.post(
    "/{asset_uuid}/buy",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Comprar uma debênture",
    description="O valor sai do caixa da conta que opera, a partir do mínimo da oferta e até o que resta dela.",
)
def buy_debenture(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: AssetUuid,
    payload: DebentureAmountRequest,
):
    simulation.buy_debenture(client_id, asset_uuid, payload.amount)


@debentures_router.get(
    "/{asset_uuid}/sale-preview",
    response_model=DebentureSalePreviewDTO,
    summary="Prever a venda de uma debênture",
    description="O valor na curva, o preço do dia pela taxa que a nota de hoje paga, o imposto e o que entra no caixa. Não altera nada.",
)
def preview_debenture_sale(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: AssetUuid,
    amount: QueryAmount,
):
    return simulation.preview_debenture_sale(client_id, asset_uuid, amount)


@debentures_router.post(
    "/{asset_uuid}/sell",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Vender uma debênture antes do vencimento",
    description="Vende ao preço do dia, já sem o imposto de renda.",
)
def sell_debenture(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: AssetUuid,
    payload: DebentureAmountRequest,
):
    simulation.sell_debenture(client_id, asset_uuid, payload.amount)


@debentures_router.post(
    "/claims/{claim_id}/sell",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}},
    summary="Vender o crédito de um calote",
    description="Aceita a oferta à vista pelo crédito e deixa de esperar o acordo. Só enquanto a oferta vale.",
)
def sell_debenture_claim(
    simulation: ActiveSimulation, player: CurrentPlayer, claim_id: ClaimId
):
    raise NotImplementedYetError


@debentures_router.get(
    "/grades/{ticker}",
    response_model=StockGradeDTO,
    summary="Ver a nota de risco de uma ação",
    description="A nota de uma empresa da bolsa, a oscilação anual e a queda desde o pico de 12 meses que a formam, e a nota de cada mês. Ação com menos de 6 meses de preço não tem nota.",
)
def get_stock_grade(simulation: ActiveSimulation, player: CurrentPlayer, ticker: str):
    return simulation.get_stock_grade(ticker)
