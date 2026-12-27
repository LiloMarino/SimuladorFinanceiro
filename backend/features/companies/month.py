"""
O fechamento do mês de uma empresa. As funções recebem o estado e devolvem o novo, com o
caixa já movido; quem chama guarda. A ordem do mês:

1. `produce`: compra o material, o do contrato e depois o do fornecedor do computador, e
   produz até o plano, a capacidade e o caixa; soma ao estoque pelo custo e paga a folha.
2. `sell`: vende a parte do mercado que lhe cabe (e, no fornecedor, o que o contrato leva),
   até onde o estoque alcança, pelo custo médio.
3. `close_month`: paga a qualidade e as multas, desconta o desgaste e os juros, que somam
   à dívida; fecha o lucro, o imposto e a retirada do dono.

O custo da unidade é o material mais a folha das fábricas dividida pelo que elas
produziram: fábrica parada encarece cada unidade, e a folha sem nenhuma unidade vai direto
para o custo do mês.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_DOWN, Decimal

from backend.core.dto.company import CompanyMonthDTO, CompanyPlanDTO
from backend.core.enum import CompanySalesLimit
from backend.core.money import CENT
from backend.features.companies.market import step_quality
from backend.features.companies.rules import (
    FACTORY_CLOSE_REFUND,
    FACTORY_LIFE_MONTHS,
    LIQUIDATION_SHARE,
    LOSS_OFFSET_LIMIT,
    SEVERANCE_WAGES,
    TAX_RATE,
)
from backend.features.ventures.room_money import STORED


def _money(value: Decimal) -> Decimal:
    return value.quantize(STORED)


@dataclass(frozen=True)
class Factory:
    """Uma fábrica: o que custou, o que ainda vale e quando fica pronta."""

    factory_id: int
    opened_on: date
    ready_on: date
    cost: Decimal
    book_value: Decimal

    def ready(self, on: date) -> bool:
        return on >= self.ready_on


@dataclass(frozen=True)
class CompanyState:
    """O que a empresa tem e deve entre um mês e outro."""

    cash: Decimal
    # O estoque de produto, pelo custo médio
    stock_units: int = 0
    stock_value: Decimal = Decimal(0)
    # O material que sobrou do contrato, pelo custo
    material_units: Decimal = Decimal(0)
    material_value: Decimal = Decimal(0)
    # 1 é a média do setor
    quality: Decimal = Decimal(1)
    # O prejuízo acumulado que ainda abate o imposto
    tax_loss: Decimal = Decimal(0)
    factories: tuple[Factory, ...] = ()
    # O que a empresa deve nas debêntures
    debt: Decimal = Decimal(0)

    @property
    def factories_value(self) -> Decimal:
        return sum((factory.book_value for factory in self.factories), Decimal(0))

    @property
    def equity(self) -> Decimal:
        return (
            self.cash
            + self.stock_value
            + self.material_value
            + self.factories_value
            - self.debt
        )

    def ready_factories(self, on: date) -> list[Factory]:
        return [factory for factory in self.factories if factory.ready(on)]


@dataclass(frozen=True)
class MonthCosts:
    """Os preços que a empresa paga no mês."""

    # Quantas unidades de material cada unidade produzida gasta
    material_ratio: Decimal
    # O preço da unidade de material no fornecedor do computador
    material_price: Decimal
    # A folha de cada fábrica pronta
    factory_wages: Decimal
    # Quantas unidades cada fábrica pronta produz
    factory_capacity: int


@dataclass(frozen=True)
class Delivery:
    """O material que um contrato entregou no mês, pago ao fornecedor na entrega."""

    units: int
    price: Decimal


@dataclass(frozen=True)
class Production:
    """O que saiu das fábricas no mês e o que custou."""

    produced: int
    # O que segurou a produção: o plano, a capacidade das fábricas ou o caixa
    held_by: CompanySalesLimit | None
    material_used: Decimal
    wages: Decimal
    # A folha de um mês sem nenhuma unidade produzida: custo do mês, fora do estoque
    idle_wages: Decimal


@dataclass(frozen=True)
class Sale:
    """O que saiu do estoque: as unidades, o que rendeu e o custo médio delas."""

    units: int = 0
    revenue: Decimal = Decimal(0)
    cost: Decimal = Decimal(0)

    def __add__(self, other: Sale) -> Sale:
        return Sale(
            self.units + other.units,
            self.revenue + other.revenue,
            self.cost + other.cost,
        )


@dataclass(frozen=True)
class MonthCharges:
    """Os custos do mês fora do estoque. As multas são as pagas menos as recebidas."""

    interest: Decimal = Decimal(0)
    # As multas de entrega, que se pagam no fechamento
    fines: Decimal = Decimal(0)
    # As multas de rompimento, já pagas no dia: entram no lucro, fora do caixa do fechamento
    break_fines: Decimal = Decimal(0)
    # O valor contábil que se perde ao fechar fábrica, e a rescisão
    write_off: Decimal = Decimal(0)
    severance: Decimal = Decimal(0)


NO_CHARGES = MonthCharges()


@dataclass(frozen=True)
class MonthClose:
    """O fechamento: o novo estado, o mês para a tela e o que o dono retirou."""

    state: CompanyState
    month: CompanyMonthDTO
    pretax: Decimal
    payout: Decimal


def capacity_of(state: CompanyState, costs: MonthCosts, on: date) -> int:
    return len(state.ready_factories(on)) * costs.factory_capacity


def produce(
    state: CompanyState,
    plan: CompanyPlanDTO,
    costs: MonthCosts,
    on: date,
    deliveries: Sequence[Delivery] = (),
) -> tuple[CompanyState, Production]:
    """Compra o material e produz. O contrato entrega e é pago antes; o que falta vem do
    fornecedor do computador, até onde o caixa deixa depois da folha. O material do
    contrato que sobra fica para o mês seguinte."""
    cash = state.cash
    material_units = state.material_units
    material_value = state.material_value
    for delivery in deliveries:
        paid = _money(delivery.units * delivery.price)
        cash -= paid
        material_units += delivery.units
        material_value += paid

    ready = len(state.ready_factories(on))
    wages = costs.factory_wages * ready
    capacity = ready * costs.factory_capacity
    spare = max(Decimal(0), cash - wages)
    by_cash = int(
        ((material_units + spare / costs.material_price) / costs.material_ratio)
        .quantize(STORED, ROUND_DOWN)
        .to_integral_value(ROUND_DOWN)
    )
    produced = max(0, min(plan.production, capacity, by_cash))
    if produced == plan.production:
        held_by = None
    elif produced == by_cash and by_cash < capacity:
        held_by = CompanySalesLimit.CASH
    else:
        held_by = CompanySalesLimit.CAPACITY

    needed = costs.material_ratio * produced
    from_stock = min(needed, material_units)
    stock_cost = (
        _money(material_value * from_stock / material_units)
        if material_units > 0
        else Decimal(0)
    )
    bought = min(spare, _money((needed - from_stock) * costs.material_price))
    material_used = stock_cost + bought
    cash -= bought + wages

    idle = wages if produced == 0 else Decimal(0)
    stock_value = state.stock_value
    if produced > 0:
        stock_value += material_used + wages
    state = replace(
        state,
        cash=cash,
        stock_units=state.stock_units + produced,
        stock_value=stock_value,
        material_units=material_units - from_stock,
        material_value=material_value - stock_cost,
    )
    return state, Production(produced, held_by, material_used, wages, idle)


def sell(state: CompanyState, units: int, price: Decimal) -> tuple[CompanyState, Sale]:
    """Vende até `units` do estoque a `price`, pelo custo médio."""
    units = max(0, min(units, state.stock_units))
    if units == 0:
        return state, Sale()
    cost = (
        state.stock_value
        if units == state.stock_units
        else _money(state.stock_value * units / state.stock_units)
    )
    revenue = _money(units * price)
    state = replace(
        state,
        cash=state.cash + revenue,
        stock_units=state.stock_units - units,
        stock_value=state.stock_value - cost,
    )
    return state, Sale(units, revenue, cost)


def company_tax(pretax: Decimal, tax_loss: Decimal) -> tuple[Decimal, Decimal]:
    """O imposto sobre o lucro do mês e o prejuízo acumulado que sobra: o prejuízo de meses
    anteriores abate até `LOSS_OFFSET_LIMIT` do lucro."""
    if pretax <= 0:
        return Decimal(0), tax_loss - pretax
    offset = min(tax_loss, _money(pretax * LOSS_OFFSET_LIMIT))
    return _money((pretax - offset) * TAX_RATE), tax_loss - offset


def depreciate(state: CompanyState, on: date) -> tuple[CompanyState, Decimal]:
    """O desgaste do mês das fábricas prontas: o custo dividido pela vida, até zerar."""
    total = Decimal(0)
    factories: list[Factory] = []
    for factory in state.factories:
        if not factory.ready(on):
            factories.append(factory)
            continue
        worn = min(factory.book_value, _money(factory.cost / FACTORY_LIFE_MONTHS))
        total += worn
        factories.append(replace(factory, book_value=factory.book_value - worn))
    return replace(state, factories=tuple(factories)), total


@dataclass(frozen=True)
class FactoryClosing:
    """Quanto fechar uma fábrica devolve ao caixa e quanto custa ao lucro."""

    refund: Decimal
    write_off: Decimal
    severance: Decimal


def open_factory(
    state: CompanyState, factory_id: int, on: date, ready_on: date, cost: Decimal
) -> CompanyState:
    """Paga uma fábrica nova, que entra no balanço pelo custo."""
    factory = Factory(factory_id, on, ready_on, cost, cost)
    return replace(state, cash=state.cash - cost, factories=(*state.factories, factory))


def close_factory(
    state: CompanyState, factory_id: int, factory_wages: Decimal, on: date
) -> tuple[CompanyState, FactoryClosing]:
    """Fecha uma fábrica: devolve metade do valor contábil e paga as folhas de rescisão. A
    fábrica ainda em obra não tem folha a rescindir."""
    factory = next(f for f in state.factories if f.factory_id == factory_id)
    refund = _money(factory.book_value * FACTORY_CLOSE_REFUND)
    severance = factory_wages * SEVERANCE_WAGES if factory.ready(on) else Decimal(0)
    factories = tuple(f for f in state.factories if f.factory_id != factory_id)
    state = replace(state, cash=state.cash + refund - severance, factories=factories)
    return state, FactoryClosing(refund, factory.book_value - refund, severance)


@dataclass(frozen=True)
class Liquidation:
    """O que a venda forçada de uma empresa quebrada põe no caixa."""

    factories: Decimal
    # O produto em estoque e o material que sobrou de contrato
    stock: Decimal


def liquidate(state: CompanyState) -> tuple[CompanyState, Liquidation]:
    """Vende o estoque e as fábricas por uma fração do valor contábil. O caixa paga os
    credores, e o que sobra deles é dos donos das ações."""
    proceeds = Liquidation(
        factories=(state.factories_value * LIQUIDATION_SHARE).quantize(
            STORED, ROUND_DOWN
        ),
        stock=((state.stock_value + state.material_value) * LIQUIDATION_SHARE).quantize(
            STORED, ROUND_DOWN
        ),
    )
    state = replace(
        state,
        cash=state.cash + proceeds.factories + proceeds.stock,
        stock_units=0,
        stock_value=Decimal(0),
        material_units=Decimal(0),
        material_value=Decimal(0),
        factories=(),
    )
    return state, proceeds


def payout_amount(profit: Decimal, share: Decimal, cash: Decimal) -> Decimal:
    """O que o dono tira: a parte do lucro do mês que ele escolheu, até o caixa."""
    wanted = max(Decimal(0), profit) * share
    return max(Decimal(0), min(wanted, cash)).quantize(CENT, ROUND_DOWN)


def close_month(
    opening: CompanyState,
    state: CompanyState,
    plan: CompanyPlanDTO,
    production: Production,
    sale: Sale,
    month: date,
    quality_target: Decimal,
    charges: MonthCharges = NO_CHARGES,
    market_share: Decimal = Decimal(0),
    limit: CompanySalesLimit = CompanySalesLimit.DEMAND,
) -> MonthClose:
    """Fecha o mês: paga a qualidade, as multas e a rescisão, desconta o desgaste e fecha o
    lucro e o imposto; o dono retira a parte do plano; a qualidade anda até o nível que o
    gasto sustenta. O juro entra no lucro e soma à dívida de `state`, que o título paga no
    vencimento. `opening` é o estado da abertura do mês, de onde sai o caixa do mês."""
    state, depreciation = depreciate(state, month)
    depreciation += charges.write_off
    quality_cost = plan.quality_budget
    cost_of_goods = sale.cost + production.idle_wages
    pretax = (
        sale.revenue
        - cost_of_goods
        - quality_cost
        - depreciation
        - charges.interest
        - charges.fines
        - charges.break_fines
        - charges.severance
    )
    tax, tax_loss = company_tax(pretax, state.tax_loss)
    profit = pretax - tax
    cash = state.cash - quality_cost - charges.fines - tax
    payout = payout_amount(profit, plan.payout, cash)
    state = replace(
        state,
        cash=cash - payout,
        debt=state.debt + charges.interest,
        tax_loss=tax_loss,
        quality=step_quality(state.quality, quality_target),
    )
    material_per_unit = (
        (production.material_used / production.produced).quantize(CENT)
        if production.produced
        else Decimal(0)
    )
    dto = CompanyMonthDTO(
        month=month,
        produced=production.produced,
        sold=sale.units,
        stock_units=state.stock_units,
        price=plan.price,
        material_cost_per_unit=material_per_unit,
        revenue=sale.revenue,
        cost_of_goods=cost_of_goods,
        quality_cost=quality_cost,
        depreciation=depreciation,
        interest=charges.interest,
        fines=charges.fines + charges.break_fines,
        severance=charges.severance,
        tax=tax,
        profit=profit,
        payout=payout,
        cash_change=state.cash - opening.cash,
        equity=state.equity,
        market_share=market_share,
        limit=limit,
    )
    return MonthClose(state, dto, pretax, payout)


def sales_limit(production: Production, offered: int, sold: int) -> CompanySalesLimit:
    """O que segurou a venda: a procura, quando o mercado levou menos do que havia em
    estoque; senão, o que segurou a produção (o plano conta como a capacidade escolhida)."""
    if sold < offered:
        return CompanySalesLimit.DEMAND
    return production.held_by or CompanySalesLimit.CAPACITY
