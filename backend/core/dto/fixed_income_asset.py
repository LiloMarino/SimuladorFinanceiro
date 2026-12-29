import uuid
from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from backend.core.dto.base import BaseDTO
from backend.core.enum import CreditGrade, FixedIncomeType, RateIndexType


class FixedIncomeAssetDTO(BaseDTO):
    asset_uuid: UUID = Field(default_factory=uuid.uuid4)
    name: str
    issuer: str
    investment_type: FixedIncomeType
    rate_index: RateIndexType
    maturity_date: date
    interest_rate: Decimal
    # Resgatável em qualquer pregão pelo valor do dia, e não só no vencimento
    daily_liquidity: bool = False
    # Máximo que cada jogador aplica no título; None é sem teto
    player_cap: Decimal | None = None
    # Último dia em que a oferta aceita aporte; None é sem prazo
    offered_until: date | None = None
    # Quanto o prêmio de risco do país somou à taxa do título na emissão (fração ao ano); só o Tesouro, só com a expansão de governo
    risk_premium: Decimal | None = None


class FixedIncomeOfferDTO(FixedIncomeAssetDTO):
    """O título com o que ele rende hoje e o IR que paga no primeiro dia e no vencimento."""

    index_rate: Decimal
    # Taxa do título combinada com o indexador do dia: o que ele rende ao ano hoje.
    # None quando a partida esconde a taxa equivalente
    effective_annual_rate: Decimal | None
    tax_exempt: bool
    income_tax_rate_at_start: Decimal
    income_tax_rate_at_maturity: Decimal
    # Só a conta em dólar: o dólar de hoje em reais e o IOF do câmbio cobrado na entrada
    fx_rate: Decimal | None = None
    fx_iof_rate: Decimal | None = None
    # A oferta é da profissão de quem a vê (o CDB da casa do Bancário), e só ele a recebe
    profession_offer: bool = False
    # Só o título de banco da sala: quem o emitiu e quanto ainda cabe aplicar nele
    bank_id: int | None = None
    # O que ainda cabe aplicar: o título de banco da sala e a debênture, que têm volume
    available: Decimal | None = None
    # A vitrine de hoje aceita aporte no título; fora dela quem aplicou só guarda ou resgata
    in_catalog: bool = True
    # CDB, LCI e LCA têm a garantia do FGC
    fgc_covered: bool = False
    # Só a debênture: a nota de risco de hoje, a ação do emissor da bolsa, o aporte mínimo e o
    # dia do calote
    credit_grade: CreditGrade | None = None
    ticker: str | None = None
    min_amount: Decimal | None = None
    defaulted_on: date | None = None


class FixedIncomeListingDTO(FixedIncomeOfferDTO):
    """A linha da lista de renda fixa de uma conta: o título e o que ela tem nele."""

    # O valor de hoje do que a conta tem no título; nulo no que ela não tem
    held_value: Decimal | None = None
