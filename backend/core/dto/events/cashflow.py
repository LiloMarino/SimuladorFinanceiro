from decimal import Decimal

from backend.core.dto.base import BaseDTO
from backend.core.dto.events.base_event import PortfolioEventDTO
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.enum import CashflowEventType


class ProfessionDetailDTO(BaseDTO):
    """O dado que a profissão grava no lançamento além do valor: a fração vendida da empresa, o desvio do preço, os dólares do fim da trava e o teto da comissão; cada campo vem só no lançamento dele."""

    # A fração do capital que a venda do Empreendedor tirou (0.25 = 25%)
    sold_share: Decimal | None = None
    # O preço salvo contra a referência do dia da troca (0.5 = 50% acima)
    price_deviation: Decimal | None = None
    # O dólar combinado da trava que acabou e o dólar do dia em que ela acabou
    locked_dollar: Decimal | None = None
    spot_dollar: Decimal | None = None
    # Se a comissão do Corretor bateu o teto no mês; só no salário do Corretor
    commission_capped: bool | None = None


class CashflowEventDTO(PortfolioEventDTO):
    event_type: CashflowEventType
    amount: Decimal
    # Qual imprevisto foi; nulo nos outros eventos
    life_event_key: str | None = None
    # O ativo de que veio o dividendo; nulo nos eventos que não vêm de um ativo
    ticker: str | None = None
    # O código da opção ou do contrato futuro que moveu o caixa; nulo nos outros lançamentos
    derivative_code: str | None = None
    # Quantos papéis a compra, a venda ou a subscrição moveu; nulo nos outros lançamentos
    quantity: Decimal | None = None
    # No resgate automático, o tipo do débito que ele cobriu (aluguel, juro, imposto...); nulo nos outros lançamentos
    covered_type: CashflowEventType | None = None
    # No lançamento do Locador sobre um imóvel (ficou vago, voltou a alugar, reajuste, venda, compra), o imóvel; nulo nos outros lançamentos
    property_detail: PropertyDetailDTO | None = None
    # Na venda do Empreendedor, na troca de preço do Autônomo, no fim da trava do Exportador e no salário do Corretor, o dado da profissão; nulo nos outros lançamentos
    profession_detail: ProfessionDetailDTO | None = None
