from decimal import Decimal

from backend.core.dto.events.base_event import PortfolioEventDTO
from backend.core.enum import EquityEventType, OrderType


class EquityEventDTO(PortfolioEventDTO):
    ticker: str
    event_type: EquityEventType
    quantity: Decimal
    price: Decimal
    # O fator de impacto do preço do ativo no dia do evento: 1 sem impacto
    impact_factor: Decimal
    # O tipo da ordem de origem da execução (a stop e a OCO executam a mercado e levam o tipo
    # delas); nulo nos eventos que não vêm de uma ordem e nas linhas anteriores à coluna
    order_type: OrderType | None = None
