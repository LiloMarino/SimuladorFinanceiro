from decimal import Decimal
from uuid import UUID

from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.enum import (
    OrderType,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
)


class StrategyEventDTO(BaseEventDTO):
    """Uma linha do registro da estratégia: ordem enviada ou mudança de modo."""

    player_id: int
    # A gestora dona da linha; ausente, a linha é da conta pessoal do jogador
    fund_id: int | None = None
    kind: StrategyLogKind
    strategy_key: StrategyKey | None = None
    # Parâmetros em vigor, nas linhas que ligam, trocam ou mudam a estratégia
    params: dict | None = None
    action: StrategyAction | None = None
    ticker: str | None = None
    # Título de renda fixa, nas aplicações e resgates
    asset_uuid: UUID | None = None
    # Empréstimo, nas operações de crédito
    loan_id: UUID | None = None
    # Quantidade da ordem; nas linhas de modo, quantas ordens abertas foram canceladas
    quantity: Decimal | None = None
    price: Decimal | None = None
    order_type: OrderType | None = None
    order_id: str | None = None
    reason: str | None = None
    status: StrategyOrderStatus | None = None
    # Mensagem da recusa ou traceback do erro
    detail: str | None = None
