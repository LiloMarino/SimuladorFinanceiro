"""O que as telas de opções e de contratos futuros mostram, pronto."""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import Field

from backend.core.dto.base import BaseDTO
from backend.core.enum import (
    DerivativeEventType,
    FutureContract,
    OptionKind,
    OrderAction,
)

# O que um final do vencimento marca: as duas pontas, o preço de hoje, o combinado e o empate
type OutcomeKind = Literal["fall", "today", "strike", "break_even", "rise"]


class OptionSeriesDTO(BaseDTO):
    """Uma série de opções de uma ação, com os preços de agora e o que a conta tem dela."""

    code: str
    kind: OptionKind
    expiry: date
    strike: Decimal
    # A distância do preço combinado ao preço de hoje (-0.05 = -5%); nula na série que saiu
    # da tabela e a conta ainda tem
    distance: Decimal | None
    distance_label: str | None
    price: Decimal
    # O que o jogador paga para comprar e o que recebe para vender, por opção
    buy_price: Decimal
    sell_price: Decimal
    # O preço combinado menos o preço da ação
    strike_gap: Decimal
    # Chances pela conta do modelo (0.4 = 40%): a opção ser usada, e terminar com ganho quem
    # compra e quem vende aos preços de agora
    exercise_chance: Decimal
    buy_gain_chance: Decimal
    sell_gain_chance: Decimal
    # A garantia de um lote vendido sem as ações
    guarantee_per_lot: Decimal
    # Positiva comprada, negativa vendida
    held_quantity: Decimal
    held_covered: Decimal


class OptionExpiryDTO(BaseDTO):
    expiry: date
    # Pregões até o vencimento
    sessions_left: int
    series: list[OptionSeriesDTO]


class OptionSeriesPageDTO(BaseDTO):
    ticker: str
    # Por que a ação não tem opções para a conta; nulo quando tem
    refusal: str | None
    # Pregões de histórico que ainda faltam para a ação ter opções
    missing_sessions: int
    spot: Decimal | None
    # A oscilação anualizada usada no preço (0.3 = 30%) e o juro do ano
    volatility: Decimal | None
    rate: Decimal
    lot: Decimal
    # Ações à vista na conta, e quantas delas estão livres para cobrir uma opção de compra
    shares: Decimal
    free_shares: Decimal
    # Ações à vista que nenhuma opção de venda comprada protege
    unprotected_shares: Decimal
    expiries: list[OptionExpiryDTO]


class PayoffPointDTO(BaseDTO):
    """O resultado, em reais, se a ação terminar o vencimento a `price`."""

    price: Decimal
    result: Decimal


class PayoffOutcomeDTO(BaseDTO):
    """Um final do vencimento com a conta aberta: `result` é a soma das parcelas."""

    kind: OutcomeKind
    price: Decimal
    # A variação sobre o preço de hoje (0.2 = +20%)
    change: Decimal
    # O que a opção paga no vencimento: positivo para quem comprou, negativo para quem vendeu
    option: Decimal
    # O preço das opções: pago é negativo, recebido é positivo
    premium: Decimal
    # O ganho ou a perda das ações desde hoje; nulo na leitura sem as ações
    shares: Decimal | None
    result: Decimal


class PayoffDTO(BaseDTO):
    """Uma leitura do que acontece no vencimento."""

    # Até cinco finais, do preço menor para o maior
    outcomes: list[PayoffOutcomeDTO]
    # Os pontos da linha do gráfico: as pontas, o preço combinado e o de empate
    line: list[PayoffPointDTO]
    # Nulo quando a perda não tem limite
    max_loss: Decimal | None
    break_even: Decimal | None


class SharesPayoffDTO(BaseDTO):
    """As duas leituras de quem tem as ações à vista, contadas a partir do preço de hoje."""

    # Ações que entram na conta: tantas quantas as opções
    shares: Decimal
    with_option: PayoffDTO
    # A linha das ações sem a opção, na mesma faixa de preços
    shares_only: list[PayoffPointDTO]


class FundRoomDTO(BaseDTO):
    """O limite de alavancagem da gestora: o usado, o teto e o que a ordem soma."""

    used: Decimal
    limit: Decimal
    added: Decimal


class OptionOrderDTO(BaseDTO):
    ticker: str = Field(max_length=12)
    kind: OptionKind
    expiry: date
    strike: Decimal = Field(gt=0)
    action: OrderAction
    quantity: Decimal = Field(gt=0)


class HeldSeriesDTO(BaseDTO):
    """A posição que a conta já tem na série, somada à que a ordem abre."""

    # As opções que a conta já tem, sem sinal
    quantity: Decimal
    # A perda máxima do conjunto; nula quando não tem limite
    max_loss: Decimal | None
    # A mesma perda contando as ações; nula quando elas não cobrem o conjunto
    max_loss_with_shares: Decimal | None


class OptionPreviewDTO(BaseDTO):
    order: OptionOrderDTO
    code: str
    # Por que a ordem não vai; nulo quando vai
    refusal: str | None
    spot: Decimal
    price: Decimal
    # O que entra (positivo) ou sai (negativo) do caixa pelo preço das opções
    premium: Decimal
    # Quantas a ordem encerra da posição e quantas abre
    closing: Decimal
    opening: Decimal
    # O resultado do que a ordem encerra; nulo quando só abre
    realized_result: Decimal | None
    # Das opções de compra vendidas na posição que fica: quantas prendem ações e quantas pedem
    # garantia
    covered: Decimal
    naked: Decimal
    # Quanto a ordem prende (positivo) ou solta (negativo) de garantia, e o total que fica
    guarantee_change: Decimal
    guarantee: Decimal
    cash_after: Decimal
    exercise_chance: Decimal
    gain_chance: Decimal
    # A posição que fica na série; zero quando a ordem a encerra inteira
    quantity_after: Decimal
    # O vencimento do que a ordem abre, ao preço dela; nulo quando ela só encerra
    payoff: PayoffDTO | None
    with_shares: SharesPayoffDTO | None
    # Presente quando a ordem soma a uma posição que a conta já tem na série
    held_series: HeldSeriesDTO | None
    fund_room: FundRoomDTO | None


class FutureContractQuoteDTO(BaseDTO):
    """Um vencimento de contrato futuro, com o preço de agora e o que a conta tem dele."""

    contract: FutureContract
    code: str
    expiry: date
    sessions_left: int
    # Pontos na bolsa; reais por US$ 1.000 no dólar
    price: Decimal
    buy_price: Decimal
    sell_price: Decimal
    # O preço em reais por US$ 1, só no dólar
    unit_price: Decimal | None
    # O Ibovespa (pontos) ou o dólar (R$) à vista do dia
    spot: Decimal
    contract_value: Decimal
    # A garantia de um contrato e o que ele ganha ou perde a cada 1% de preço
    guarantee: Decimal
    per_percent: Decimal
    held_quantity: Decimal


class FutureContractsPageDTO(BaseDTO):
    # Por que a conta não opera contratos futuros; nulo quando opera
    refusal: str | None
    contracts: list[FutureContractQuoteDTO]


class FutureContractOrderDTO(BaseDTO):
    contract: FutureContract
    expiry: date
    action: OrderAction
    quantity: Decimal = Field(gt=0)


class FutureContractPreviewDTO(BaseDTO):
    order: FutureContractOrderDTO
    code: str
    refusal: str | None
    price: Decimal
    spot: Decimal
    contract_value: Decimal
    closing: Decimal
    opening: Decimal
    realized_result: Decimal | None
    guarantee_change: Decimal
    guarantee: Decimal
    cash_after: Decimal
    # A posição que fica, e o que ela ganha ou perde com 1% de alta e de queda
    quantity_after: Decimal
    rise_result: Decimal
    fall_result: Decimal
    # Quanto o preço anda contra a posição que fica, em fração, até o jogo ter de fechá-la;
    # nulo sem posição ou com a ordem recusada
    bearable_move: Decimal | None
    fund_room: FundRoomDTO | None


class OptionPositionDTO(BaseDTO):
    code: str
    ticker: str
    kind: OptionKind
    expiry: date
    sessions_left: int
    strike: Decimal
    # Positiva comprada, negativa vendida
    quantity: Decimal
    covered: Decimal
    naked: Decimal
    # Ações à vista que a opção de venda comprada protege
    protected_shares: Decimal
    spot: Decimal
    entry_price: Decimal
    price: Decimal
    # O que a posição vale hoje: a vendida é obrigação e entra negativa
    value: Decimal
    result: Decimal
    # O preço da ação no vencimento em que a opção não dá lucro nem prejuízo
    break_even: Decimal | None
    guarantee: Decimal


class SettlementDTO(BaseDTO):
    session: date
    value: Decimal


class FutureContractPositionDTO(BaseDTO):
    code: str
    contract: FutureContract
    expiry: date
    sessions_left: int
    opened_on: date
    # Positiva comprada, negativa vendida
    quantity: Decimal
    entry_price: Decimal
    price: Decimal
    spot: Decimal
    # O que ainda falta acertar: zero logo depois do acerto do dia
    value: Decimal
    # O ganho ou a perda desde a abertura
    result: Decimal
    guarantee: Decimal
    per_percent: Decimal
    settlements: list[SettlementDTO]
    settlements_total: Decimal


class ClosedDerivativeDTO(BaseDTO):
    """A conta de um encerramento."""

    code: str
    ticker: str | None
    kind: OptionKind | None
    contract: FutureContract | None
    expiry: date
    strike: Decimal | None
    closed_on: date
    reason: DerivativeEventType
    bought: bool
    quantity: Decimal
    # O preço da ação (ou o preço à vista) no vencimento; antes dele, o preço de saída
    price: Decimal
    expired: bool
    # No vencimento da opção: quanto a ação passou do preço combinado, por opção
    difference: Decimal | None
    # Recebido (positivo) ou pago (negativo) no encerramento
    amount: Decimal
    # Pago (negativo) ou recebido (positivo) na abertura
    entry_amount: Decimal
    entry_price: Decimal
    result: Decimal
    # O jogo fechou porque o caixa não cobria a garantia
    margin_cut: bool


class DerivativeCallDTO(BaseDTO):
    """A chamada de garantia em aberto de uma posição."""

    code: str
    contract: FutureContract | None
    ticker: str | None
    kind: OptionKind | None
    amount: Decimal
    # A abertura do pregão em que a posição fecha sem o dinheiro
    deadline: date


class DerivativePositionsDTO(BaseDTO):
    options: list[OptionPositionDTO]
    futures: list[FutureContractPositionDTO]
    closed: list[ClosedDerivativeDTO]
    calls: list[DerivativeCallDTO]
    total_value: Decimal
    total_guarantee: Decimal
