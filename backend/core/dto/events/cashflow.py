from decimal import Decimal

from backend.core.dto.events.base_event import PortfolioEventDTO
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.enum import CashflowEventType


class CashflowEventDTO(PortfolioEventDTO):
    event_type: CashflowEventType
    amount: Decimal
    # Qual imprevisto foi; nulo nos outros eventos
    life_event_key: str | None = None
    # O ativo de que veio o dividendo; nulo nos eventos que não vêm de um ativo
    ticker: str | None = None
    # Quantos papéis a compra, a venda ou a subscrição moveu; nulo nos outros lançamentos
    quantity: Decimal | None = None
    # No resgate automático, o tipo do débito que ele cobriu (aluguel, juro, imposto...); nulo nos outros lançamentos
    covered_type: CashflowEventType | None = None
    # No lançamento do Locador sobre um imóvel (ficou vago, voltou a alugar, reajuste, venda, compra), o imóvel; nulo nos outros lançamentos
    property_detail: PropertyDetailDTO | None = None
