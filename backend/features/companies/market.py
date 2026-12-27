"""O mercado de um setor no mês: a procura que a economia dá, os preços e custos do setor e
quem vende quanto. Um mercado por setor e partida, dividido entre as empresas dos
jogadores e os concorrentes do computador."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal

from backend.core.enum import CompanySector
from backend.features.companies.rules import (
    COMPUTER_WEIGHT,
    FACTORY_COST_SHARE,
    INDUSTRY,
    MAX_DEMAND,
    MIN_DEMAND,
    QUALITY_BUDGET_SHARE,
    QUALITY_CEILING,
    QUALITY_FLOOR,
    QUALITY_SPEED,
    SECTORS,
    SUPPLIER_MARKUP,
)
from backend.features.ventures.room_money import STORED


@dataclass(frozen=True)
class Economy:
    """O que a economia do mês diz aos setores. Taxas em fração ao ano."""

    unemployment: Decimal
    selic: Decimal
    # O IPCA e o crescimento real do PIB dos últimos 12 meses
    ipca: Decimal
    gdp: Decimal
    # O dólar em reais hoje e na data-base da partida
    dollar: Decimal
    start_dollar: Decimal
    # Quanto o IPCA e o PIB real acumularam desde a data-base: 1,10 é 10% a mais
    price_index: Decimal = Decimal(1)
    real_index: Decimal = Decimal(1)


def start_price(sector: CompanySector, start_dollar: Decimal) -> Decimal:
    """O preço médio da data-base em reais: a exportadora converte pelo dólar daquele dia."""
    price = SECTORS[sector].average_price
    if sector is CompanySector.EXPORTER:
        return price * start_dollar
    return price


def cost_price(sector: CompanySector, economy: Economy) -> Decimal:
    """O preço médio da data-base corrigido pelo IPCA: a base dos custos do setor."""
    return start_price(sector, economy.start_dollar) * economy.price_index


def driver_value(sector: CompanySector, economy: Economy) -> Decimal:
    """O indicador que move o setor: desemprego, juro real, dólar ou PIB de 12 meses."""
    match sector:
        case CompanySector.RETAIL:
            return economy.unemployment
        case CompanySector.BUILDER:
            return economy.selic - economy.ipca
        case CompanySector.EXPORTER:
            return economy.dollar
        case CompanySector.INDUSTRY:
            return economy.gdp


def demand_factor(sector: CompanySector, economy: Economy) -> Decimal:
    """A procura sobre a normal: anda com o indicador, nos dois lados do ponto neutro, entre o
    piso e o teto. A exportadora vende sempre o mesmo volume."""
    rule = SECTORS[sector]
    if rule.driver_neutral is None:
        return Decimal(1)
    points = (driver_value(sector, economy) - rule.driver_neutral) * 100
    return max(MIN_DEMAND, min(MAX_DEMAND, 1 + rule.demand_per_point * points))


def average_price(sector: CompanySector, economy: Economy) -> Decimal:
    """O preço médio do setor hoje, o dos concorrentes do computador. O da exportadora é o
    preço em dólar convertido pelo dólar de hoje."""
    if sector is CompanySector.EXPORTER:
        return SECTORS[sector].average_price * economy.dollar
    return cost_price(sector, economy)


def computer_supply_price(economy: Economy) -> Decimal:
    """O que o fornecedor do computador cobra por unidade da indústria."""
    return average_price(CompanySector.INDUSTRY, economy) * (1 + SUPPLIER_MARKUP)


def material_ratio(sector: CompanySector) -> Decimal:
    """Quantas unidades de material cada unidade produzida gasta. O varejo e a construtora
    compram unidades da indústria, que o contrato também entrega; os outros setores, um
    material próprio por unidade."""
    rule = SECTORS[sector]
    if not rule.buys_from_industry:
        return Decimal(1)
    material = rule.material_share * rule.average_price
    return material / (INDUSTRY.average_price * (1 + SUPPLIER_MARKUP))


def material_price(sector: CompanySector, economy: Economy) -> Decimal:
    """O preço da unidade de material no fornecedor do computador. A parte do material no
    preço médio sai deste preço vezes `material_ratio`."""
    rule = SECTORS[sector]
    if rule.buys_from_industry:
        return computer_supply_price(economy)
    return rule.material_share * cost_price(sector, economy)


def factory_cost(min_capital: Decimal, economy: Economy) -> Decimal:
    """O preço de uma fábrica nova: uma fração do capital mínimo, corrigida pelo IPCA."""
    return (FACTORY_COST_SHARE * min_capital * economy.price_index).quantize(STORED)


def factory_capacity(
    sector: CompanySector, min_capital: Decimal, start_dollar: Decimal
) -> int:
    """Quantas unidades por mês uma fábrica produz: o que ela fatura cheia, ao preço médio da
    data-base, sobre esse preço."""
    revenue = SECTORS[sector].factory_turnover * FACTORY_COST_SHARE * min_capital
    return int(revenue / start_price(sector, start_dollar))


def factory_wages(sector: CompanySector, capacity: int, economy: Economy) -> Decimal:
    """A folha de uma fábrica pronta por mês, produzindo ou não."""
    wages = SECTORS[sector].wage_share * cost_price(sector, economy) * capacity
    return wages.quantize(STORED)


def market_units(sector: CompanySector, base: Decimal, economy: Economy) -> int:
    """Quantas unidades o setor vende no mês, somando todas as empresas: o que a sala aportou
    (`base`), o PIB real e a procura. A exportadora vende sempre o mesmo volume."""
    units = (
        base
        * SECTORS[sector].market_revenue_share
        / start_price(sector, economy.start_dollar)
    )
    if sector is not CompanySector.EXPORTER:
        units *= economy.real_index * demand_factor(sector, economy)
    return int(units)


def quality_reference(
    sector: CompanySector, capacity: int, economy: Economy
) -> Decimal:
    """O gasto por mês que sustenta a qualidade média (1), para fábricas de `capacity`
    unidades somadas."""
    return QUALITY_BUDGET_SHARE * capacity * cost_price(sector, economy)


def quality_target(budget: Decimal, reference: Decimal) -> Decimal:
    """O nível de qualidade que o gasto do mês sustenta: o piso sem gasto, 1 no gasto de
    referência, até o teto."""
    if reference <= 0:
        return QUALITY_FLOOR
    level = QUALITY_FLOOR + (1 - QUALITY_FLOOR) * budget / reference
    return min(QUALITY_CEILING, level).quantize(STORED)


def step_quality(quality: Decimal, target: Decimal) -> Decimal:
    """A qualidade anda uma fração do caminho até o nível que o gasto sustenta."""
    return (quality + QUALITY_SPEED * (target - quality)).quantize(STORED)


def weight(
    sector: CompanySector, quality: Decimal, price: Decimal, average: Decimal
) -> Decimal:
    """O quanto uma empresa atrai quem compra: a qualidade elevada a `q` vezes o
    preço médio sobre o preço elevado a `e`."""
    rule = SECTORS[sector]
    if quality <= 0 or price <= 0:
        return Decimal(0)
    quality_part = (quality.ln() * rule.quality_weight).exp()
    price_part = ((average / price).ln() * rule.price_weight).exp()
    return quality_part * price_part


@dataclass(frozen=True)
class Offer:
    """Uma empresa disputando o mercado do mês."""

    weight: Decimal
    # O estoque que ela tem para vender
    available: int


def share_sales(units: int, offers: Sequence[Offer]) -> list[int]:
    """Quanto cada empresa vende: a fatia é o peso sobre a soma, com os concorrentes do
    computador como um peso fixo. A procura que uma empresa não atende, por falta de
    estoque, vai para as outras, e os concorrentes do computador nunca faltam."""
    sold = [0] * len(offers)
    active = {i for i, offer in enumerate(offers) if offer.available > 0}
    remaining = Decimal(units)
    while active:
        total = COMPUTER_WEIGHT + sum((offers[i].weight for i in active), Decimal(0))
        fair = {i: remaining * offers[i].weight / total for i in active}
        short = {i for i in active if fair[i] >= offers[i].available}
        if not short:
            for i in active:
                sold[i] = int(fair[i].to_integral_value(ROUND_DOWN))
            break
        for i in short:
            sold[i] = offers[i].available
            remaining -= offers[i].available
        active -= short
    return sold


def market_share(sold: int, units: int) -> Decimal:
    """A fatia do setor que uma empresa vendeu no mês."""
    if units <= 0:
        return Decimal(0)
    return (Decimal(sold) / units).quantize(STORED)
