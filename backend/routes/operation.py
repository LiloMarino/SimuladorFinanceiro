import logging
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, Field, model_validator

from backend.core import repository
from backend.core.dto.candle import MarketQuoteDTO
from backend.core.dto.candle_patterns import CandlePatternsDTO
from backend.core.dto.dividends import AssetCorporateEventsDTO
from backend.core.dto.fixed_income_asset import (
    FixedIncomeListingDTO,
    FixedIncomeOfferDTO,
)
from backend.core.dto.fixed_income_projection import (
    FixedIncomeQuoteDTO,
    FixedIncomeRedemptionDTO,
    FixedIncomeRedemptionQuoteDTO,
)
from backend.core.dto.order import AttachedExitDTO, OrderDTO
from backend.core.dto.order_preview import (
    OrderPreviewDTO,
    OrderPreviewRequest,
    TradeDTO,
)
from backend.core.dto.state_company import (
    StateCompanyDetailDTO,
    StateCompanyYearDTO,
    StatePricePointDTO,
)
from backend.core.dto.stock_details import StockDetailsDTO
from backend.core.dto.technical_indicators import (
    IndicatorsRequestDTO,
    TechnicalIndicatorsDTO,
)
from backend.core.dto.treasury import (
    TreasuryCatalogDTO,
    TreasuryHistoryPointDTO,
    TreasuryPositionDTO,
    TreasurySaleQuoteDTO,
)
from backend.core.enum import OrderAction, OrderType
from backend.core.exceptions.http_exceptions import (
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.money import round_cents, to_decimal
from backend.core.runtime.user_manager import UserManager
from backend.features.simulation.fixed_income_preview_kinds import (
    REDEMPTION_QUOTE,
    TREASURY_SALE,
    redemption_subject,
)
from backend.features.technical_analysis.assistance import ensure_chart_hints
from backend.features.technical_analysis.patterns import build_candle_patterns
from backend.features.technical_analysis.summary import price_frame
from backend.features.variable_income.entities.order import (
    ATTACHED_EXIT_ORDER_TYPE_REFUSAL,
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.routes.dependencies import (
    AccountId,
    ActingClient,
    ActiveSimulation,
    ClientID,
    CurrentPlayer,
)
from backend.routes.tags import ApiTag

logger = logging.getLogger(__name__)

operation_router = APIRouter(prefix="/api")


class SubmitOrderRequest(BaseModel):
    # Exatamente um tamanho: a quantidade, o valor que a compra a mercado pode gastar, ou o
    # limite inteiro (todo o caixa na compra, toda a posição livre na venda), contado no servidor
    quantity: Decimal | None = Field(default=None, gt=0, decimal_places=8)
    amount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    max_size: bool | None = None
    type: OrderType
    action: OrderAction
    limit_price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    # Só na ordem stop: o preço que arma a ordem
    trigger_price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    # Na ordem stop de uma posição: o preço do alvo, que faz dela uma ordem OCO (alvo + proteção)
    target_price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    # A confirmação explícita da venda a descoberto ou da compra com margem: sem ela a ordem
    # só vende o que o jogador tem e só compra com o caixa
    leveraged: bool = False
    # Na compra, ou na venda a descoberto, a mercado ou limitada: o alvo e a proteção que a ordem
    # arma sozinha ao executar, com a quantidade executada; em porcentagem valem sobre o preço médio
    attached_exit: AttachedExitDTO | None = None

    @model_validator(mode="after")
    def exactly_one_size(self):
        sizes = (
            (self.quantity is not None)
            + (self.amount is not None)
            + bool(self.max_size)
        )
        if sizes != 1:
            raise ValueError(
                "Informe exatamente um tamanho: a quantidade, o valor ou o máximo"
            )
        return self


class CancelOrderRequest(BaseModel):
    order_id: str


class RedeemFixedIncomeRequest(BaseModel):
    # Quanto o jogador quer receber no caixa, líquido de IOF e IR; sem ele, tudo o que dá
    # para receber hoje
    amount: Decimal | None = Field(default=None, gt=0)


class BuyFixedIncomeRequest(BaseModel):
    quantity: Decimal = Field(..., gt=0)


class SellTreasuryRequest(BaseModel):
    # O valor bruto de mercado a vender; sem ele, o título inteiro
    gross: Decimal | None = Field(default=None, gt=0)


class SubmitOrderResponse(BaseModel):
    order_id: str
    status: str
    # O que a ordem executou no envio: zero na que ficou esperando no livro, e menos que o pedido na
    # compra a mercado que parou no caixa ou no valor
    quantity: Decimal
    # O que a execução movimentou em reais (quantidade x preço de cada fatia)
    total: Decimal


@operation_router.get(
    "/variable-income",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=list[MarketQuoteDTO],
    summary="Listar ativos de renda variável",
    description="Retorna os ativos de renda variável com a cotação do dia, os últimos 30 fechamentos e o setor.",
)
def get_variable_income(simulation: ActiveSimulation):
    """
    Lista todos os ativos de renda variável.
    """
    return simulation.get_market()


@operation_router.get(
    "/variable-income/{asset}",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=StockDetailsDTO | None,
    summary="Obter detalhes de um ativo",
    description="Retorna as informações detalhadas de um ativo de renda variável específico.",
)
def get_variable_income_details(simulation: ActiveSimulation, asset: str):
    """
    Retorna os detalhes de um ativo de renda variável.
    """
    stock = simulation.get_stock_details(asset)
    if not stock:
        raise NotFoundError("Ativo não encontrado.")
    return stock


@operation_router.get(
    "/variable-income/{asset}/state-company",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=StateCompanyDetailDTO | None,
    summary="Obter a estatal de um ativo",
    description="Retorna o que a tela da ação mostra de uma estatal: origem, preço, valor justo por ação, dividendo por ação dos 12 últimos meses fechados, política de dividendos em vigor e a próxima já ordenada, beta, se quem vê pode dar ordem agora e quem tem as ações (governo, formador, outros jogadores, bots, gestoras e você). Devolve nulo quando o ativo não é de estatal da partida ou a partida não usa a expansão Governo & Política. A estatal importada traz o preço, o provento dos 12 últimos meses e a política.",
)
def get_variable_income_state_company(
    client_id: ClientID, simulation: ActiveSimulation, asset: str
):
    # Quem não joga a partida vê a estatal sem posição própria
    return simulation.get_state_company_detail(UserManager.get_player(client_id), asset)


@operation_router.get(
    "/variable-income/{asset}/state-company/months",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=StateCompanyYearDTO | None,
    summary="Lucro e dividendo de um ano de uma estatal",
    description="Retorna os meses de um ano da estatal fundada, por ação (lucro, dividendo, política, controle de preço, fração do lucro paga e o motivo), os totais do ano e do anterior e os anos que existem. Sem `year`, o do último mês fechado. Devolve nulo quando o ativo não é de estatal fundada ou nenhum mês dela fechou; ano sem resultado é erro 404.",
)
def get_variable_income_state_company_months(
    simulation: ActiveSimulation, asset: str, year: int | None = None
):
    return simulation.get_state_company_year(asset, year)


@operation_router.get(
    "/variable-income/{asset}/state-company/history",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=list[StatePricePointDTO],
    summary="Preço e valor justo de uma estatal desde a fundação",
    description="Retorna, mês a mês, o último fechamento e o valor justo por ação da estatal fundada: a fundação, cada mês fechado e, na vendida, o mês da venda. Lista vazia fora da estatal fundada.",
)
def get_variable_income_state_company_history(simulation: ActiveSimulation, asset: str):
    return simulation.get_state_company_history(asset)


@operation_router.get(
    "/variable-income/{asset}/corporate-events",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=AssetCorporateEventsDTO,
    summary="Proventos e desdobramentos de um ativo",
    description=(
        "O histórico de proventos, desdobramentos e grupamentos do ativo até a data da "
        "simulação, com as ações do jogador em cada data ex e o que ele recebeu, além do "
        "rendimento de 12 meses e o rendimento sobre o preço médio."
    ),
)
def get_variable_income_corporate_events(
    client_id: ClientID, simulation: ActiveSimulation, asset: str
):
    events = simulation.get_asset_corporate_events(client_id, asset)
    if events is None:
        raise NotFoundError("Ativo não encontrado.")
    return events


@operation_router.post(
    "/variable-income/{asset}/indicators",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=TechnicalIndicatorsDTO,
    summary="Indicadores técnicos de um ativo",
    description=(
        "Calcula os indicadores técnicos sobre o mesmo histórico do gráfico do ativo, "
        "que termina na data da simulação, com os parâmetros enviados. Devolve as "
        "séries pedidas em `series` e o Resumo técnico do dia, que conta todos os "
        "indicadores."
    ),
)
def get_variable_income_indicators(
    client_id: ClientID,
    simulation: ActiveSimulation,
    asset: str,
    payload: IndicatorsRequestDTO,
):
    result = simulation.watch_indicators(client_id, asset, payload)
    if result is None:
        raise NotFoundError("Ativo não encontrado.")
    return result


@operation_router.get(
    "/variable-income/{asset}/patterns",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=CandlePatternsDTO,
    summary="Padrões de vela de um ativo",
    description=(
        "Os padrões de vela do histórico do ativo até a data da simulação, cada um com a "
        "variação do preço 5 pregões depois e se foi para o lado que o padrão sugere, e "
        "quantas vezes cada padrão acertou. Recusa quando as dicas de análise técnica "
        "estão desligadas na partida."
    ),
)
def get_variable_income_patterns(simulation: ActiveSimulation, asset: str):
    ensure_chart_hints(simulation.settings)
    stock = simulation.get_stock_details(asset)
    if not stock:
        raise NotFoundError("Ativo não encontrado.")
    return build_candle_patterns(price_frame(stock.history))


def _build_order(
    order_type: OrderType,
    payload: SubmitOrderRequest,
    *,
    placed_on: date,
    client_id: UUID,
    ticker: str,
    size: Decimal,
    action: OrderAction,
) -> Order:
    """A ordem do tipo pedido, com o que cada tipo exige no corpo."""
    if order_type == OrderType.MARKET:
        return MarketOrder(
            placed_on=placed_on,
            client_id=client_id,
            ticker=ticker,
            size=size,
            action=action,
            budget=payload.amount,
            leveraged=payload.leveraged,
            attached_exit=payload.attached_exit,
        )
    if order_type == OrderType.LIMIT:
        if payload.limit_price is None:
            raise UnprocessableEntityError("Informe o preço limite")
        return LimitOrder(
            placed_on=placed_on,
            client_id=client_id,
            ticker=ticker,
            size=size,
            action=action,
            price=payload.limit_price,
            leveraged=payload.leveraged,
            attached_exit=payload.attached_exit,
        )
    if payload.attached_exit is not None:
        raise UnprocessableEntityError(ATTACHED_EXIT_ORDER_TYPE_REFUSAL)
    return _build_stop(
        order_type,
        payload,
        placed_on=placed_on,
        client_id=client_id,
        ticker=ticker,
        size=size,
        action=action,
    )


def _build_stop(
    order_type: OrderType,
    payload: SubmitOrderRequest,
    *,
    placed_on: date,
    client_id: UUID,
    ticker: str,
    size: Decimal,
    action: OrderAction,
) -> StopOrder:
    """A ordem stop (ou stop limitada) com o gatilho e, na limitada, o preço que o corpo traz."""
    if payload.trigger_price is None:
        raise UnprocessableEntityError("Informe o preço do gatilho")
    if order_type == OrderType.STOP_LIMIT and payload.limit_price is None:
        raise UnprocessableEntityError("Informe o preço limite")
    return StopOrder(
        placed_on=placed_on,
        client_id=client_id,
        ticker=ticker,
        size=size,
        action=action,
        trigger_price=payload.trigger_price,
        price=payload.limit_price if order_type == OrderType.STOP_LIMIT else None,
        leveraged=payload.leveraged,
    )


def _build_exit_pair(
    order_type: OrderType,
    payload: SubmitOrderRequest,
    *,
    placed_on: date,
    client_id: UUID,
    ticker: str,
    size: Decimal,
    action: OrderAction,
) -> tuple[LimitOrder, StopOrder]:
    """O alvo (limitada) e a proteção (stop) da ordem OCO, ligados pelo mesmo grupo."""
    if order_type not in (OrderType.STOP, OrderType.STOP_LIMIT):
        raise UnprocessableEntityError(
            "O tipo da ordem OCO é o da proteção: stop ou stop limitada"
        )
    if payload.target_price is None:
        raise UnprocessableEntityError("Informe o alvo")
    if payload.quantity is None or payload.max_size or payload.amount is not None:
        raise UnprocessableEntityError("A ordem OCO pede a quantidade")
    if payload.leveraged:
        raise UnprocessableEntityError(
            "A ordem OCO protege a posição que o jogador tem"
        )
    protection = _build_stop(
        order_type,
        payload,
        placed_on=placed_on,
        client_id=client_id,
        ticker=ticker,
        size=size,
        action=action,
    )
    target = LimitOrder(
        placed_on=placed_on,
        client_id=client_id,
        ticker=ticker,
        size=size,
        action=action,
        price=payload.target_price,
    )
    group_id = str(uuid4())
    target.group_id = group_id
    protection.group_id = group_id
    return target, protection


@operation_router.post(
    "/variable-income/{asset}/orders",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=SubmitOrderResponse,
    summary="Submeter ordem de compra/venda",
    description="Cria e submete uma nova ordem (a mercado, limitada, stop ou stop limitada) para o ativo especificado. Com target_price na ordem stop, envia o par OCO: alvo e proteção da posição, em que a execução de um cancela o outro.",
)
def submit_order(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset: str,
    payload: SubmitOrderRequest,
):
    """
    Submete uma nova ordem para o ativo.
    """
    order_type_enum = payload.type
    action_enum = payload.action

    if payload.amount is not None and not (
        order_type_enum == OrderType.MARKET and action_enum == OrderAction.BUY
    ):
        raise UnprocessableEntityError("O valor só vale na compra a mercado")

    # Na compra por valor a quantidade nasce no create_order, com o book de agora
    size = payload.quantity if payload.quantity is not None else Decimal(0)
    if payload.target_price is not None:
        if payload.attached_exit is not None:
            raise UnprocessableEntityError(
                "A ordem OCO já é a saída: não leva alvo e proteção anexados"
            )
        target, protection = _build_exit_pair(
            order_type_enum,
            payload,
            placed_on=simulation.get_current_date(),
            client_id=client_id,
            ticker=asset,
            size=size,
            action=action_enum,
        )
        logger.debug(
            "Ordem OCO recebida: %s %sx %s alvo %s (cliente %s)",
            action_enum.value,
            size,
            asset,
            payload.target_price,
            client_id,
        )
        simulation.create_exit_pair(target, protection)
        # A resposta nomeia a proteção; o cancelamento por qualquer perna desfaz o par
        return SubmitOrderResponse(
            order_id=protection.id,
            status=protection.status.name,
            quantity=Decimal(0),
            total=Decimal(0),
        )
    order = _build_order(
        order_type_enum,
        payload,
        placed_on=simulation.get_current_date(),
        client_id=client_id,
        ticker=asset,
        size=size,
        action=action_enum,
    )

    logger.debug(
        "Ordem recebida: %s %s %sx %s (cliente %s)",
        order_type_enum.value,
        action_enum.value,
        size,
        asset,
        client_id,
    )
    simulation.create_order(order, fill_max=bool(payload.max_size))
    return SubmitOrderResponse(
        order_id=order.id,
        status=order.status.name,
        quantity=order.executed,
        total=round_cents(to_decimal(order.notional), ROUND_HALF_EVEN),
    )


@operation_router.delete(
    "/variable-income/{asset}/orders",
    tags=[ApiTag.VARIABLE_INCOME],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar ordem",
    description="Remove uma ordem ativa do livro de ordens para o ativo informado.",
)
def cancel_order(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset: str,
    payload: CancelOrderRequest,
):
    """
    Cancela uma ordem existente.
    """
    order_id = payload.order_id
    logger.debug("Cancelamento recebido: ordem %s de %s", order_id, asset)

    canceled = simulation.cancel_order(order_id=order_id, client_id=client_id)
    if not canceled:
        raise NotFoundError("Ordem não encontrada")


@operation_router.post(
    "/variable-income/{asset}/order-preview",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=OrderPreviewDTO,
    summary="Prévia de uma ordem",
    description="Preço estimado, total, caixa antes e depois, quantidade máxima e, na venda, o lucro e o IR que a ordem acrescenta ao mês.",
)
def preview_order(
    client_id: ClientID,
    account: AccountId,
    simulation: ActiveSimulation,
    asset: str,
    payload: OrderPreviewRequest,
):
    return simulation.watch_order_preview(client_id, account, asset, payload)


# Execuções mostradas na aba Histórico do livro de ofertas
TRADES_LIMIT = 50


@operation_router.get(
    "/variable-income/{asset}/trades",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=list[TradeDTO],
    summary="Execuções da sala no ativo",
    description="As últimas compras e vendas executadas por todos os jogadores da partida no ativo, mais recentes primeiro. Só quem joga a partida.",
)
def list_trades(simulation: ActiveSimulation, _player: CurrentPlayer, asset: str):
    return repository.portfolio.get_trades(simulation.settings.id, asset, TRADES_LIMIT)


@operation_router.get(
    "/variable-income/{asset}/orders",
    tags=[ApiTag.VARIABLE_INCOME],
    response_model=list[OrderDTO],
    summary="Listar ordens do livro",
    description="Lista todas as ordens ativas (BUY + SELL) no livro de ordens para o ativo especificado. Só quem joga a partida.",
)
def list_order_book(simulation: ActiveSimulation, _player: CurrentPlayer, asset: str):
    """
    Lista todas as ordens no livro de ordens do ativo.
    """
    orders = simulation.get_orders(asset)
    return orders


@operation_router.get(
    "/fixed-income",
    tags=[ApiTag.FIXED_INCOME],
    response_model=list[FixedIncomeListingDTO],
    summary="Listar ativos de renda fixa",
    description="Retorna CDB, LCI, LCA, conta em dólar e debênture à venda numa lista só, com a taxa equivalente do dia, a proteção, a isenção e o IR, mais o que a conta tem fora da vitrine; o que ela tem leva o valor de hoje.",
)
def get_fixed_income(simulation: ActiveSimulation, client_id: ActingClient):
    """
    Lista a renda fixa da conta: o que está à venda e o que ela tem.
    """
    return simulation.get_fixed_offers(client_id)


@operation_router.get(
    "/fixed-income/{asset_uuid}",
    tags=[ApiTag.FIXED_INCOME],
    response_model=FixedIncomeOfferDTO,
    summary="Obter detalhes de renda fixa",
    description="Retorna o título com a taxa equivalente do dia, a isenção e a alíquota de IR no vencimento.",
)
def get_fixed_income_details(
    simulation: ActiveSimulation, client_id: ActingClient, asset_uuid: str
):
    """
    Retorna os detalhes de um ativo de renda fixa.
    """
    fixed = simulation.get_fixed_offer(client_id, asset_uuid)
    if not fixed:
        raise NotFoundError("Ativo não encontrado.")
    return fixed


@operation_router.get(
    "/fixed-income/{asset_uuid}/projection",
    tags=[ApiTag.FIXED_INCOME],
    response_model=FixedIncomeQuoteDTO,
    summary="Projetar investimento em renda fixa",
    description="Projeta o valor aplicado hoje até o vencimento: bruto, IR e líquido. Pós-fixados usam o último valor conhecido do indexador.",
)
def get_fixed_income_projection(
    simulation: ActiveSimulation,
    client_id: ClientID,
    account: AccountId,
    asset_uuid: str,
    amount: Annotated[Decimal, Query(ge=0)] = Decimal(0),
):
    """
    Projeta um investimento no ativo de renda fixa.
    """
    return simulation.watch_fixed_income_projection(
        client_id, account, asset_uuid, amount
    )


@operation_router.post(
    "/fixed-income/{asset_uuid}/buy",
    tags=[ApiTag.FIXED_INCOME],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Comprar ativo de renda fixa",
    description="Realiza a compra de um ativo de renda fixa com a quantidade especificada.",
)
def buy_fixed_income(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: str,
    payload: BuyFixedIncomeRequest,
):
    """
    Compra um ativo de renda fixa.
    """
    fixed = simulation.get_fixed_asset(client_id, asset_uuid)
    if not fixed:
        raise NotFoundError("Ativo de renda fixa não encontrado")

    quantity = payload.quantity

    simulation.buy_fixed_income(client_id, fixed, quantity)


@operation_router.get(
    "/fixed-income/{asset_uuid}/redemption",
    tags=[ApiTag.FIXED_INCOME],
    response_model=FixedIncomeRedemptionQuoteDTO,
    summary="Cotar resgate de renda fixa",
    description="Cota o resgate hoje de um título de liquidez diária: o bruto que sai do título, o IOF, o IR e o líquido que chega ao caixa, para o valor pedido ou para tudo o que dá para receber.",
)
def get_fixed_income_redemption(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    account: AccountId,
    asset_uuid: str,
    amount: Annotated[
        Decimal | None,
        Query(gt=0, description="Sem ele, tudo o que dá para receber hoje"),
    ] = None,
):
    """
    Cota o resgate de uma posição de liquidez diária.
    """
    return simulation.watch_preview(
        REDEMPTION_QUOTE,
        player,
        redemption_subject(asset_uuid, amount),
        (asset_uuid, amount),
        account,
    )


@operation_router.post(
    "/fixed-income/{asset_uuid}/redeem",
    tags=[ApiTag.FIXED_INCOME],
    response_model=FixedIncomeRedemptionDTO,
    summary="Resgatar ativo de renda fixa",
    description="Resgata de um título de liquidez diária o valor líquido que o jogador quer receber no caixa, ou, sem valor, tudo o que dá para receber hoje. Quando o banco emissor não tem caixa para pagar, ele quebra no pedido e a resposta explica.",
)
def redeem_fixed_income(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: str,
    payload: RedeemFixedIncomeRequest,
):
    """
    Resgata um ativo de renda fixa de liquidez diária.
    """
    fixed = simulation.get_fixed_asset(client_id, asset_uuid)
    if not fixed:
        raise NotFoundError("Ativo de renda fixa não encontrado")

    return simulation.redeem_fixed_income(client_id, fixed, payload.amount)


@operation_router.get(
    "/treasury",
    tags=[ApiTag.TREASURY],
    response_model=TreasuryCatalogDTO,
    summary="Listar os títulos do Tesouro",
    description="Os seis títulos à venda no mês, com a taxa aberta em base e prêmio de risco, o que rendem hoje, até quando ficam à venda e a data da próxima revisão. Com a expansão de governo, traz também o termômetro do risco.",
)
def get_treasury(simulation: ActiveSimulation):
    """
    Lista o catálogo do Tesouro Direto.
    """
    return simulation.get_treasury()


@operation_router.get(
    "/treasury/history",
    tags=[ApiTag.TREASURY],
    response_model=list[TreasuryHistoryPointDTO],
    summary="Histórico das taxas do Tesouro",
    description="Um ponto por mês desde a largada: Selic, IPCA, o prêmio de risco, a dívida ÷ PIB e a taxa de cada título do catálogo do mês.",
)
def get_treasury_history(simulation: ActiveSimulation):
    """
    Série mensal das taxas do Tesouro.
    """
    return simulation.get_treasury_history()


@operation_router.get(
    "/treasury/positions",
    tags=[ApiTag.TREASURY],
    response_model=list[TreasuryPositionDTO],
    summary="Listar as posições do jogador no Tesouro",
    description="Cada título do Tesouro que o jogador tem: a taxa da compra e a de hoje, o aplicado, o rendimento da curva, a marcação a mercado e o valor de venda.",
)
def get_treasury_positions(simulation: ActiveSimulation, client_id: ActingClient):
    """
    Lista as posições do jogador no Tesouro.
    """
    return simulation.get_treasury_positions(client_id)


@operation_router.get(
    "/treasury/{asset_uuid}/quote",
    tags=[ApiTag.TREASURY],
    response_model=TreasurySaleQuoteDTO,
    summary="Cotar a venda de um título do Tesouro",
    description="Cota a venda hoje, a mercado, de um valor bruto do título ou dele inteiro: IOF, IR, o líquido que chega ao caixa e a comparação com esperar até o vencimento.",
)
def get_treasury_sale_quote(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    account: AccountId,
    asset_uuid: UUID,
    gross: Annotated[
        Decimal | None, Query(ge=0, description="Sem ele, o título inteiro")
    ] = None,
):
    """
    Cota a venda de um título do Tesouro.
    """
    return simulation.watch_preview(
        TREASURY_SALE, player, str(asset_uuid), (asset_uuid, gross), account
    )


@operation_router.post(
    "/treasury/{asset_uuid}/sell",
    tags=[ApiTag.TREASURY],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Vender um título do Tesouro",
    description="Vende o título a mercado em qualquer dia útil, inteiro ou em parte, pelo valor bruto informado.",
)
def sell_treasury(
    simulation: ActiveSimulation,
    client_id: ActingClient,
    asset_uuid: UUID,
    payload: SellTreasuryRequest,
):
    """
    Vende um título do Tesouro a mercado.
    """
    simulation.sell_treasury(client_id, asset_uuid, payload.gross)
