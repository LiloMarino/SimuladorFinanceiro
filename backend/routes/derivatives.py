from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Query

from backend.core.dto.derivative import (
    DerivativePositionsDTO,
    FutureContractOrderDTO,
    FutureContractPreviewDTO,
    FutureContractsPageDTO,
    OptionOrderDTO,
    OptionPreviewDTO,
    OptionSeriesPageDTO,
)
from backend.routes.dependencies import (
    AccountId,
    ActingClient,
    ActiveSimulation,
    ClientID,
)
from backend.routes.tags import ApiTag

derivatives_router = APIRouter(prefix="/api/derivatives", tags=[ApiTag.DERIVATIVES])


@derivatives_router.get(
    "/options/{ticker}",
    response_model=OptionSeriesPageDTO,
    summary="Séries de opções de um ativo",
    description="As opções de compra e de venda do ativo por vencimento e preço combinado, com o preço de hoje, as chances pela conta do modelo, a garantia e o que a conta tem de cada uma.",
)
def get_option_series(
    client_id: ClientID,
    account: AccountId,
    simulation: ActiveSimulation,
    ticker: str,
    strike: Annotated[
        Decimal | None,
        Query(
            gt=0,
            description="Preço combinado que está na tela: entra nos vencimentos em que já esteve à venda",
        ),
    ] = None,
):
    return simulation.watch_option_series(client_id, account, ticker, strike)


@derivatives_router.post(
    "/options/preview",
    response_model=OptionPreviewDTO,
    summary="Prévia de uma ordem de opção",
    description="O que entra ou sai do caixa, a garantia, o resultado no vencimento em alguns preços da ação e o motivo da recusa, quando houver.",
)
def preview_option_order(
    client_id: ClientID,
    account: AccountId,
    simulation: ActiveSimulation,
    payload: OptionOrderDTO,
):
    return simulation.watch_option_preview(client_id, account, payload)


@derivatives_router.post(
    "/options/orders",
    response_model=DerivativePositionsDTO,
    summary="Negociar uma opção",
    description="Compra ou vende a mercado. A ordem contra uma posição aberta primeiro a encerra.",
)
def submit_option_order(
    client_id: ActingClient,
    simulation: ActiveSimulation,
    payload: OptionOrderDTO,
):
    return simulation.trade_option(client_id, payload)


@derivatives_router.get(
    "/futures",
    response_model=FutureContractsPageDTO,
    summary="Contratos futuros à venda",
    description="Os vencimentos do contrato da bolsa e do contrato de dólar, com o preço, a garantia e o que a conta tem de cada um.",
)
def get_futures(client_id: ClientID, account: AccountId, simulation: ActiveSimulation):
    return simulation.get_futures(client_id, account)


@derivatives_router.post(
    "/futures/preview",
    response_model=FutureContractPreviewDTO,
    summary="Prévia de uma ordem de contrato futuro",
    description="Preço, garantia, ganho ou perda a cada 1% e o motivo da recusa, quando houver.",
)
def preview_future_order(
    client_id: ClientID,
    account: AccountId,
    simulation: ActiveSimulation,
    payload: FutureContractOrderDTO,
):
    return simulation.watch_future_preview(client_id, account, payload)


@derivatives_router.post(
    "/futures/orders",
    response_model=DerivativePositionsDTO,
    summary="Negociar um contrato futuro",
    description="Compra ou vende a mercado. A ordem contra uma posição aberta primeiro a encerra.",
)
def submit_future_order(
    client_id: ActingClient,
    simulation: ActiveSimulation,
    payload: FutureContractOrderDTO,
):
    return simulation.trade_future(client_id, payload)


@derivatives_router.get(
    "/positions",
    response_model=DerivativePositionsDTO,
    summary="Opções e contratos futuros da conta",
    description="As posições abertas, as encerradas com a conta de cada uma e as chamadas de garantia.",
)
def get_derivative_positions(
    client_id: ClientID, account: AccountId, simulation: ActiveSimulation
):
    return simulation.get_derivative_positions(client_id, account)
