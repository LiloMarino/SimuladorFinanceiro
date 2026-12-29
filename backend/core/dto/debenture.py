"""Debêntures: os títulos de dívida que as empresas da bolsa e as dos jogadores emitem, a
carteira de quem aplica, os créditos de um calote e a nota de risco de uma ação.

Taxas em fração ao ano (0,015 é 1,5%) e dinheiro em reais com 2 casas."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import Field

from backend.core.dto.base import BaseDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import (
    CreditGrade,
    DebentureKind,
    FixedIncomeType,
    RateIndexType,
)

Amount = Annotated[Decimal, Field(gt=0, decimal_places=2)]


class DebentureIssuerDTO(BaseDTO):
    """Quem emitiu: uma empresa da bolsa (pelo ticker) ou a empresa de um jogador."""

    name: str
    ticker: str | None
    company_id: int | None


class DebentureOfferDTO(BaseDTO):
    """Uma debênture à venda."""

    asset_uuid: UUID
    name: str
    issuer: DebentureIssuerDTO
    kind: DebentureKind
    grade: CreditGrade
    # CDI na comum e IPCA na incentivada
    rate_index: RateIndexType
    # O adicional ao ano sobre o índice
    spread: Decimal
    # A taxa ao ano que o título paga hoje, já com o índice; nula com a ajuda desligada
    effective_annual_rate: Decimal | None
    maturity_date: date
    # O imposto de renda sobre o rendimento no resgate imediato e no vencimento; zero na incentivada
    income_tax_rate_at_start: Decimal
    income_tax_rate_at_maturity: Decimal
    volume: Decimal
    available: Decimal
    min_amount: Decimal
    # O último dia da oferta
    offered_until: date


class DebentureHoldingDTO(BaseDTO):
    """Uma debênture na carteira de quem consulta."""

    asset_uuid: UUID
    name: str
    issuer: DebentureIssuerDTO
    kind: DebentureKind
    grade_at_purchase: CreditGrade
    grade: CreditGrade
    rate_index: RateIndexType
    spread: Decimal
    maturity_date: date
    invested: Decimal
    # O que vale pela taxa da compra: o que rende se levada ao fim
    curve_value: Decimal
    # O preço do dia, pela taxa que a nota de hoje paga
    market_value: Decimal
    # O que entra no caixa vendendo hoje, já sem o imposto
    net_sale_value: Decimal


class DebentureClaimDTO(BaseDTO):
    """O que quem aplicou tem a receber de um emissor que deu calote.

    No calote da empresa de um jogador, que paga o que a liquidação render, a oferta à
    vista e a faixa de recuperação ficam vazias."""

    claim_id: int
    issuer: DebentureIssuerDTO
    defaulted_on: date
    # O que o título valia no dia do calote
    owed: Decimal
    # O que um comprador paga hoje pelo crédito, e até quando
    cash_offer: Decimal | None
    cash_offer_until: date | None
    # O dia em que o acordo paga
    settles_on: date
    # A faixa do que o acordo deve pagar, em reais
    min_recovery: Decimal | None
    max_recovery: Decimal | None
    # O que entrou no caixa, já sem o IR, e o IR retido; nulos antes do pagamento
    paid: Decimal | None
    tax: Decimal | None


class DebentureMarketDTO(BaseDTO):
    """As ofertas do dia, a carteira e os créditos de quem consulta."""

    offers: list[DebentureOfferDTO]
    holdings: list[DebentureHoldingDTO]
    claims: list[DebentureClaimDTO]


class DebentureQuoteDTO(BaseDTO):
    """O que uma aplicação rende se levada ao vencimento."""

    amount: Decimal
    gross: Decimal
    income_tax: Decimal
    net: Decimal


class DebentureSalePreviewDTO(BaseDTO):
    """O que vender hoje faz: a curva, o preço do dia e o imposto."""

    amount: Decimal
    curve_value: Decimal
    market_value: Decimal
    income_tax: Decimal
    net: Decimal


class StockGradeMonthDTO(BaseDTO):
    """A nota de uma ação na virada de um mês."""

    # O primeiro dia do mês
    month: date
    grade: CreditGrade


class StockGradeDTO(BaseDTO):
    """A nota de risco de uma empresa da bolsa e as duas partes da conta dela."""

    ticker: str
    # Só a empresa brasileira emite debênture; a de fora fica sem nota
    can_issue: bool
    # Nulas com menos de 6 meses de preço: sem nota, a empresa não emite
    grade: CreditGrade | None
    # A oscilação anual dos últimos 12 meses, em fração
    volatility: Decimal | None
    # A queda desde o pico de 12 meses: 0,15 é 15% abaixo dele
    drawdown: Decimal | None
    history: list[StockGradeMonthDTO]


class DebentureAmountRequest(BaseDTO):
    amount: Amount


class DebentureSaleRequest(BaseDTO):
    # O valor bruto de mercado a vender; sem ele, o título inteiro
    amount: Amount | None = None


class DebentureIssuanceDTO(BaseDTO):
    """A emissão gravada: o título, quem o emitiu e o volume que a sala disputa."""

    id: int
    asset: FixedIncomeAssetDTO
    # A ação da empresa da bolsa ou a empresa do jogador: uma das duas
    stock_id: int | None = None
    company_id: int | None = None
    # Só na empresa de jogador: o vendido em cada dia
    sales: dict[date, Decimal] = Field(default_factory=dict)
    # A parte de `sales` que os investidores de fora da sala compraram
    investor_sales: dict[date, Decimal] = Field(default_factory=dict)
    kind: DebentureKind
    # A nota do emissor na emissão
    grade: CreditGrade
    volume: Decimal
    sold: Decimal = Decimal(0)
    issued_on: date
    # O pregão em que saiu da venda; nulo na que está à venda
    closed_on: date | None = None
    # O dia do calote do emissor neste título
    defaulted_on: date | None = None


class DebentureClaimRecordDTO(BaseDTO):
    """O crédito gravado de um calote, com o título que o deu."""

    # Nulo até ser gravado
    id: int | None
    debenture_id: int
    player_id: int
    client_id: UUID
    asset_uuid: UUID
    asset_id: int
    investment_type: FixedIncomeType
    # O valor do título no dia do calote, o aplicado e o dia da primeira aplicação
    owed: Decimal
    applied: Decimal
    applied_since: date
    defaulted_on: date
    # Nulas no crédito sem oferta à vista
    cash_offer: Decimal | None
    cash_offer_until: date | None
    settles_on: date
    # O que foi pago de fato e quando; nulos até o pagamento
    received: Decimal | None = None
    tax: Decimal | None = None
    paid_on: date | None = None


class StockGradeRecordDTO(BaseDTO):
    """A nota gravada de uma ação num mês, com as duas partes da conta."""

    stock_id: int
    # O primeiro dia do mês
    month: date
    grade: CreditGrade
    volatility: Decimal
    drawdown: Decimal
