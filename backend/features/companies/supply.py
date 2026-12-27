"""O contrato de fornecimento entre a indústria e o varejo ou a construtora: preço e
quantidade fixos por alguns meses, em unidades da indústria. O fornecedor entrega do
estoque no começo do mês; o que falta paga multa e o comprador completa no fornecedor do
computador, que nunca falta."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal

from backend.core.enum import CompanySector
from backend.core.money import CENT
from backend.features.companies.market import (
    Economy,
    average_price,
    computer_supply_price,
)
from backend.features.companies.rules import (
    BREAK_FINE,
    CONTRACT_PRICE_BAND,
    SECTORS,
    SHORTFALL_FINE,
)


@dataclass(frozen=True)
class Contract:
    """Um contrato em vigor."""

    units_per_month: int
    price: Decimal
    months_left: int


@dataclass(frozen=True)
class Settlement:
    """O que o contrato entregou no mês e a multa da entrega que faltou."""

    contract: Contract
    delivered: int
    missing: int
    # O fornecedor paga, o comprador recebe
    fine: Decimal


def can_supply(supplier: CompanySector, buyer: CompanySector) -> bool:
    """Só a indústria fornece, e só a quem compra dela."""
    return supplier is CompanySector.INDUSTRY and SECTORS[buyer].buys_from_industry


def market_price(economy: Economy) -> Decimal:
    """O preço de mercado do contrato: o preço médio da indústria hoje."""
    return average_price(CompanySector.INDUSTRY, economy).quantize(CENT)


def price_band(economy: Economy) -> tuple[Decimal, Decimal]:
    """O menor e o maior preço que o contrato aceita: a até 30% do de mercado."""
    price = market_price(economy)
    low = (price * (1 - CONTRACT_PRICE_BAND)).quantize(CENT)
    high = (price * (1 + CONTRACT_PRICE_BAND)).quantize(CENT)
    return low, high


def valid_price(price: Decimal, economy: Economy) -> bool:
    low, high = price_band(economy)
    return low <= price <= high


def settle(contract: Contract, supplier_stock: int) -> Settlement:
    """A entrega do mês: o que o estoque do fornecedor alcança, e a multa sobre o resto."""
    delivered = max(0, min(contract.units_per_month, supplier_stock))
    missing = contract.units_per_month - delivered
    fine = (missing * contract.price * SHORTFALL_FINE).quantize(CENT)
    left = replace(contract, months_left=contract.months_left - 1)
    return Settlement(left, delivered, missing, fine)


def break_fine(contract: Contract) -> Decimal:
    """A multa de quem rompe: 20% de tudo o que falta entregar, pelo preço do contrato."""
    owed = contract.units_per_month * contract.months_left * contract.price
    return (owed * BREAK_FINE).quantize(CENT)


def monthly_saving(contract: Contract, economy: Economy) -> Decimal:
    """Quanto o comprador economiza por mês contra o fornecedor do computador; negativo
    quando o contrato sai mais caro."""
    unit = computer_supply_price(economy) - contract.price
    return (unit * contract.units_per_month).quantize(CENT)
