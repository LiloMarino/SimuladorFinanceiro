"""O contrato de fornecimento entre a indústria e o varejo ou a construtora: preço e
quantidade fixos por alguns meses, em unidades da indústria. O fornecedor entrega do
estoque no começo do mês, e o comprador paga na hora com o caixa que tem. Quem falta, um
com a mercadoria ou o outro com o dinheiro, paga a mesma multa, e o comprador completa no
fornecedor do computador, que nunca falta."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import ROUND_DOWN, Decimal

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
    """O que o contrato entregou no mês e a multa de cada ponta que faltou."""

    contract: Contract
    delivered: int
    missing: int
    # O fornecedor paga, o comprador recebe
    fine: Decimal
    # O comprador paga na entrega, pelo que o caixa dele não comprou
    buyer_fine: Decimal
    # O caixa do comprador não alcançou nem a multa dele
    buyer_broke: bool

    @property
    def paid(self) -> Decimal:
        """Tudo o que saiu do caixa do comprador na entrega."""
        return self.delivered * self.contract.price + self.buyer_fine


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


def settle(contract: Contract, supplier_stock: int, buyer_cash: Decimal) -> Settlement:
    """A entrega do mês: o que o estoque do fornecedor alcança e o caixa do comprador paga,
    e a multa de cada ponta sobre o que faltou por ela. O fornecedor nunca recebe mais do
    que o comprador tem em caixa."""
    cash = max(Decimal(0), buyer_cash)
    ready = max(0, min(contract.units_per_month, supplier_stock))
    missing = contract.units_per_month - ready
    fine = (missing * contract.price * SHORTFALL_FINE).quantize(CENT)
    delivered, owed = ready, Decimal(0)
    if ready * contract.price > cash:
        # O caixa paga as unidades e ainda a multa das que ficam
        whole_fine = ready * contract.price * SHORTFALL_FINE
        delivered = max(
            0, int((cash - whole_fine) / (contract.price * (1 - SHORTFALL_FINE)))
        )
        owed = ((ready - delivered) * contract.price * SHORTFALL_FINE).quantize(
            CENT, ROUND_DOWN
        )
    left = replace(contract, months_left=contract.months_left - 1)
    return Settlement(
        contract=left,
        delivered=delivered,
        missing=missing,
        fine=fine,
        buyer_fine=min(owed, cash),
        buyer_broke=owed > cash,
    )


def break_fine(contract: Contract) -> Decimal:
    """A multa de quem rompe: 20% de tudo o que falta entregar, pelo preço do contrato."""
    owed = contract.units_per_month * contract.months_left * contract.price
    return (owed * BREAK_FINE).quantize(CENT)


def monthly_saving(contract: Contract, economy: Economy) -> Decimal:
    """Quanto o comprador economiza por mês contra o fornecedor do computador; negativo
    quando o contrato sai mais caro."""
    unit = computer_supply_price(economy) - contract.price
    return (unit * contract.units_per_month).quantize(CENT)
