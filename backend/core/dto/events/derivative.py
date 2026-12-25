from datetime import date
from decimal import Decimal

from backend.core.dto.events.base_event import PortfolioEventDTO
from backend.core.enum import DerivativeEventType, FutureContract, OptionKind


class DerivativeEventDTO(PortfolioEventDTO):
    """
    Um evento de opção ou de contrato futuro. A posição da série é a soma das variações
    (`quantity`, `covered`, `cost`, `mark`, `guarantee`, `shortfall`) dos eventos dela.
    """

    event_type: DerivativeEventType
    # A ação da opção; nulo no contrato futuro
    ticker: str | None = None
    option_kind: OptionKind | None = None
    contract: FutureContract | None = None
    expiry: date
    strike: Decimal | None = None
    code: str
    # Quantidade com sinal: positiva compra, negativa vende
    quantity: Decimal = Decimal(0)
    # Calls vendidas que prendem ações da conta
    covered: Decimal = Decimal(0)
    # Valor de entrada, com o sinal da quantidade
    cost: Decimal = Decimal(0)
    # Valor do último acerto do contrato futuro, com o sinal da quantidade
    mark: Decimal = Decimal(0)
    guarantee: Decimal = Decimal(0)
    # O que falta de garantia ou de acerto na chamada em aberto
    shortfall: Decimal = Decimal(0)
    # O preço por unidade do negócio ou do acerto; no vencimento, o preço à vista
    price: Decimal = Decimal(0)
    # O ganho ou a perda que o evento realizou
    result: Decimal = Decimal(0)
