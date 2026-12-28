"""
A decisão do mês do empresário bot: uma função do balanço na virada do mês, do mês que
fechou e do setor para o plano do mês seguinte, a fábrica, a dívida e a abertura do capital.
O fechamento do mês e o script de calibração (`scripts/calibrate_companies.py`) usam a
mesma.

Três estilos dividem os bots: o que briga por preço, o que aposta em qualidade e o
cauteloso. Todos seguram caixa quando o setor piora, produzem menos quando o estoque sobe e
só abrem fábrica com a atual cheia.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_FLOOR, Decimal

from backend.core.dto.company import (
    MAX_DEBENTURE_TERM_MONTHS,
    MIN_DEBENTURE_TERM_MONTHS,
    CompanyMonthDTO,
    CompanyPlanDTO,
)
from backend.core.enum import CompanySector
from backend.core.money import CENT
from backend.features.companies.market import (
    Economy,
    average_price,
    computer_supply_price,
    demand_factor,
    material_ratio,
)
from backend.features.companies.month import MonthCosts
from backend.features.companies.rules import SECTORS
from backend.features.companies.supply import market_price

# A parte do lucro e do preço com casas que o plano aceita
SHARE_STEP = Decimal("0.0001")
# O que a unidade a mais precisa trazer além do material para valer baixar o preço
FILL_MARGIN = Decimal("0.9")
# A parte das fábricas, com a nova, que a procura ao preço médio precisa encher
EXPAND_FILL = Decimal("0.9")
# Quantos meses antes do vencimento o dono rola a dívida que o caixa não paga
DEBT_DUE_MONTHS = 3
# Os meses de venda que mostram uma fábrica sobrando
CLOSE_AFTER_MONTHS = 6


@dataclass(frozen=True)
class ManagerRules:
    """Como um estilo de empresário decide."""

    # O preço como fração do preço médio do setor: o de partida, a faixa e os passos por mês
    # para cima e para baixo
    start_ratio: Decimal = Decimal(1)
    min_ratio: Decimal = Decimal("0.85")
    max_ratio: Decimal = Decimal("1.6")
    price_step: Decimal = Decimal("0.02")
    price_cut: Decimal = Decimal("0.02")
    # O preço nunca fica abaixo do custo da unidade com a fábrica cheia mais esta margem
    min_margin: Decimal = Decimal("0.05")
    # O gasto com qualidade, como fração do gasto de partida do setor
    quality_share: Decimal = Decimal(1)
    # Quantos meses de custo da fábrica cheia o caixa guarda antes de retirar lucro
    cash_months: Decimal = Decimal(2)
    # A parte do lucro que o dono tira quando o caixa já guarda a reserva
    payout: Decimal = Decimal(1)
    # O estoque que sobra além do que o mês vendeu, como fração da venda
    stock_buffer: Decimal = Decimal("0.2")
    # A fábrica nova: só com as atuais cheias e tudo vendido por tantos meses seguidos, a
    # este preço sobre o médio ou mais, até este número de fábricas
    expand_ratio: Decimal = Decimal("1.1")
    expand_after_months: int = 6
    max_factories: int = 3
    # A dívida: paga a fábrica nova que o caixa não paga, até esta fração do patrimônio e
    # só com o juro abaixo do teto; zero na fração é quem não se endivida
    max_leverage: Decimal = Decimal(0)
    max_debt_rate: Decimal = Decimal("0.2")
    debt_term_months: int = 36
    # Abre o capital para pagar a fábrica nova, depois de tantos meses e um ano de lucro,
    # vendendo esta fração das ações contando as novas
    opens_capital: bool = False
    offer_after_months: int = 12
    offer_share: Decimal = Decimal("0.4")
    # O setor piora quando a procura cai mais que isto em um ano, ou fica abaixo disto
    worsening_drop: Decimal = Decimal("0.05")
    weak_demand: Decimal = Decimal("0.9")


# O gasto de partida com qualidade de cada setor, como fração do gasto que sustenta a
# qualidade média. No varejo e na construtora a qualidade se paga bem, e na exportadora
# quase nada; os números saíram da calibração, para os três estilos se equilibrarem no
# mesmo setor
SECTOR_QUALITY: dict[CompanySector, Decimal] = {
    CompanySector.RETAIL: Decimal("2.2"),
    CompanySector.BUILDER: Decimal("2.2"),
    CompanySector.EXPORTER: Decimal("0.6"),
    CompanySector.INDUSTRY: Decimal("1.2"),
}

# Briga por preço: começa abaixo do médio, sobe devagar e corta rápido, gasta menos em
# qualidade e cresce com dívida
PRICE_FIGHTER = ManagerRules(
    start_ratio=Decimal("0.95"),
    min_ratio=Decimal("0.8"),
    price_step=Decimal("0.01"),
    price_cut=Decimal("0.03"),
    quality_share=Decimal("0.8"),
    expand_ratio=Decimal("1.15"),
    expand_after_months=4,
    max_leverage=Decimal("0.5"),
)
# Aposta em qualidade: começa acima do médio, gasta mais em qualidade e cresce com sócios
QUALITY_BUILDER = ManagerRules(
    start_ratio=Decimal("1.05"),
    min_ratio=Decimal("0.95"),
    quality_share=Decimal("1.25"),
    expand_ratio=Decimal("1.3"),
    opens_capital=True,
)
# Cauteloso: guarda mais caixa, retira menos, produz com menos folga e só cresce com o
# dinheiro que tem
CAUTIOUS = ManagerRules(
    cash_months=Decimal(4),
    payout=Decimal("0.6"),
    stock_buffer=Decimal("0.1"),
    expand_ratio=Decimal("1.2"),
    expand_after_months=9,
    max_factories=2,
    worsening_drop=Decimal("0.03"),
    weak_demand=Decimal("0.95"),
)
# Os bots sorteados recebem os estilos pela ordem do sorteio
MANAGER_STYLES = (PRICE_FIGHTER, QUALITY_BUILDER, CAUTIOUS)


@dataclass(frozen=True)
class ManagerState:
    """O que o dono vê na virada do mês."""

    sector: CompanySector
    economy: Economy
    # A economia de um ano atrás, para ver se o setor piora; nula no primeiro ano
    economy_year_ago: Economy | None
    cash: Decimal
    stock_units: int
    equity: Decimal
    debt: Decimal
    # 1 é a média do setor
    quality: Decimal
    ready_factories: int
    # As fábricas ainda em obra
    building_factories: int
    costs: MonthCosts
    # O gasto por mês que sustenta a qualidade média com as fábricas prontas
    quality_reference: Decimal
    # O preço de uma fábrica nova hoje
    factory_cost: Decimal
    # Os últimos meses fechados, do mais antigo ao mais novo, e o preço médio do setor no
    # último; vazio e nulo antes do primeiro
    history: Sequence[CompanyMonthDTO]
    last_average_price: Decimal | None
    # Os meses fechados e o lucro somado dos últimos doze
    closed_months: int
    yearly_profit: Decimal
    # As ações em circulação e se a empresa já está na bolsa
    shares: Decimal
    listed: bool
    # Quanto ainda cabe de dívida nova (zero na nota CCC, que não emite) e o juro ao ano
    # que ela pagaria hoje
    debt_room: Decimal
    debt_rate: Decimal
    # O que as debêntures que vencem nos próximos meses pagam, com o juro
    debt_due: Decimal = Decimal(0)


@dataclass(frozen=True)
class ManagerDecision:
    plan: CompanyPlanDTO
    open_factory: bool = False
    close_factory: bool = False
    # O volume da debênture nova; zero quando a empresa não emite
    debenture: Decimal = Decimal(0)
    debenture_term_months: int = MIN_DEBENTURE_TERM_MONTHS
    # As ações novas da abertura de capital; zero quando a empresa não abre
    offer: Decimal = Decimal(0)


def sector_climate(sector: CompanySector, economy: Economy) -> Decimal:
    """O quanto o setor vende sobre o normal: a procura, e na exportadora, que vende sempre
    o mesmo volume, o dólar descontado o IPCA desde a data-base, que é a receita em reais."""
    if sector is CompanySector.EXPORTER:
        return economy.dollar / economy.start_dollar / economy.price_index
    return demand_factor(sector, economy)


def worsening(state: ManagerState, rules: ManagerRules) -> bool:
    """O setor piora: a procura caiu no ano mais que a folga do estilo, ou está fraca."""
    now = sector_climate(state.sector, state.economy)
    if now < rules.weak_demand:
        return True
    if state.economy_year_ago is None:
        return False
    before = sector_climate(state.sector, state.economy_year_ago)
    return now < before - rules.worsening_drop


def month_costs(state: ManagerState) -> Decimal:
    """O que um mês de fábricas cheias custa: a folha e o material."""
    costs = state.costs
    capacity = state.ready_factories * costs.factory_capacity
    material = costs.material_price * costs.material_ratio * capacity
    return costs.factory_wages * state.ready_factories + material


def unit_cost(costs: MonthCosts) -> Decimal:
    """O custo de uma unidade com a fábrica cheia: o material e a folha."""
    wages = (
        costs.factory_wages / costs.factory_capacity if costs.factory_capacity else 0
    )
    return costs.material_price * costs.material_ratio + wages


def decide(state: ManagerState, rules: ManagerRules) -> ManagerDecision:
    """
    O preço anda um passo por mês: sobe quando a fábrica cheia vendeu quase tudo, desce
    quando sobrou estoque e, onde o preço pesa muito, quando a fábrica sobra; nunca fica
    abaixo do custo da unidade. A produção é o que vendeu mais a folga do estilo, menos o
    estoque. Com o setor piorando, o dono não retira, não cresce e produz só o que vendeu.
    A fábrica nova sai do caixa, da dívida ou dos sócios, conforme o estilo.
    """
    worse = worsening(state, rules)
    capacity = state.ready_factories * state.costs.factory_capacity
    ratio = _price_ratio(state, rules, capacity)

    production = _production(state, rules, capacity, worse)
    reserve = rules.cash_months * month_costs(state)
    payout = rules.payout if state.cash > reserve and not worse else Decimal(0)

    wants_factory = (
        not worse
        and _full_streak(state, capacity) >= rules.expand_after_months
        and ratio >= rules.expand_ratio
        and _fills_new_factory(state, ratio)
        and state.building_factories == 0
        and state.ready_factories < rules.max_factories
    )
    spare = state.cash - reserve
    debenture = _refinancing(state, spare)
    offer = Decimal(0)
    opens = False
    if wants_factory and debenture == 0:
        payout = Decimal(0)
        if spare >= state.factory_cost:
            opens = True
        else:
            debenture = _debenture(state, rules, state.factory_cost - spare)
            offer = _offer(state, rules) if debenture == 0 else Decimal(0)
            # A dívida entra no caixa no mesmo mês; o dinheiro dos sócios, só no fim da
            # oferta, e a fábrica espera por ele
            opens = debenture > 0
    price = max(
        average_price(state.sector, state.economy) * ratio,
        unit_cost(state.costs) * (1 + rules.min_margin),
    )
    plan = CompanyPlanDTO(
        price=max(CENT, price.quantize(CENT)),
        production=production,
        quality_budget=(
            state.quality_reference * SECTOR_QUALITY[state.sector] * rules.quality_share
        ).quantize(CENT),
        payout=payout.quantize(SHARE_STEP),
    )
    return ManagerDecision(
        plan=plan,
        open_factory=opens,
        close_factory=_closes_factory(state),
        debenture=debenture,
        debenture_term_months=min(
            MAX_DEBENTURE_TERM_MONTHS,
            max(MIN_DEBENTURE_TERM_MONTHS, rules.debt_term_months),
        ),
        offer=offer,
    )


def _last(state: ManagerState) -> CompanyMonthDTO | None:
    return state.history[-1] if state.history else None


def _sold_out(month: CompanyMonthDTO) -> bool:
    """Vendeu quase tudo: sobrou no máximo um décimo do que vendeu."""
    return month.sold > 0 and month.stock_units <= month.sold // 10


def _full_streak(state: ManagerState, capacity: int) -> int:
    """Quantos meses seguidos, até o último, as fábricas de hoje produziram cheias e
    venderam quase tudo."""
    streak = 0
    for month in reversed(state.history):
        if capacity <= 0 or month.produced < capacity or not _sold_out(month):
            break
        streak += 1
    return streak


def _fills_new_factory(state: ManagerState, ratio: Decimal) -> bool:
    """A procura cabe numa fábrica a mais: o que a empresa venderia ao preço médio, pela
    força do preço na escolha de quem compra, enche quase todas as fábricas com a nova."""
    last = _last(state)
    if last is None:
        return False
    rule = SECTORS[state.sector]
    at_average = last.sold * (ratio.ln() * rule.price_weight).exp()
    after = (state.ready_factories + 1) * state.costs.factory_capacity
    return at_average >= after * EXPAND_FILL


def _price_ratio(state: ManagerState, rules: ManagerRules, capacity: int) -> Decimal:
    """O preço do mês seguinte sobre o médio: o do mês que fechou, um passo acima quando a
    fábrica cheia vendeu quase tudo, um abaixo quando sobrou mais de dois quintos do que
    vendeu."""
    last = _last(state)
    if last is None or not state.last_average_price:
        return rules.start_ratio
    ratio = last.price / state.last_average_price
    if _sold_out(last) and last.produced >= capacity:
        ratio *= 1 + rules.price_step
    elif (last.sold and last.stock_units > (2 * last.sold) // 5) or (
        _sold_out(last) and last.produced < capacity and _pays_to_fill(state)
    ):
        ratio *= 1 - rules.price_cut
    return min(rules.max_ratio, max(rules.min_ratio, ratio)).quantize(SHARE_STEP)


def _pays_to_fill(state: ManagerState) -> bool:
    """Vale baixar o preço para encher a fábrica que sobra: com a folha já paga, a unidade a
    mais custa só o material, e o que ela traz é o preço menos o que a baixa tira das
    outras, que é maior onde o preço pesa mais na escolha de quem compra."""
    rule = SECTORS[state.sector]
    marginal = average_price(state.sector, state.economy) * (1 - 1 / rule.price_weight)
    material = state.costs.material_price * state.costs.material_ratio
    return marginal > material * (1 + FILL_MARGIN)


def _production(
    state: ManagerState, rules: ManagerRules, capacity: int, worse: bool
) -> int:
    """Produz o que vendeu mais a folga, menos o estoque; com tudo vendido, a fábrica cheia.
    Com o setor piorando, sem folga, a não ser quando vendeu tudo: aí a venda parou no
    estoque, e produzir só o que vendeu prenderia a empresa nesse volume."""
    last = _last(state)
    if last is None or not last.sold:
        return capacity
    if _sold_out(last) and not worse:
        return capacity
    buffer = rules.stock_buffer if not worse or _sold_out(last) else Decimal(0)
    wanted = int(last.sold * (1 + buffer)) - state.stock_units
    return max(0, min(capacity, wanted))


def _debenture(state: ManagerState, rules: ManagerRules, need: Decimal) -> Decimal:
    """A debênture que paga o que falta da fábrica: até a fração do patrimônio do estilo e
    o espaço da dívida, só com o juro abaixo do teto; senão, nenhuma."""
    if rules.max_leverage <= 0 or state.debt_rate > rules.max_debt_rate:
        return Decimal(0)
    room = min(state.debt_room, rules.max_leverage * state.equity - state.debt)
    if need <= 0 or need > room:
        return Decimal(0)
    return need.quantize(CENT, ROUND_DOWN)


def _refinancing(state: ManagerState, spare: Decimal) -> Decimal:
    """A debênture que paga o vencimento que o caixa, guardada a reserva, não cobre: sem
    caixa para o vencimento a empresa quebra, então todo estilo rola a dívida que tem, até
    o espaço da dívida."""
    gap = state.debt_due - max(Decimal(0), spare)
    if gap <= 0 or gap > state.debt_room:
        return Decimal(0)
    return gap.quantize(CENT, ROUND_DOWN)


def _offer(state: ManagerState, rules: ManagerRules) -> Decimal:
    """As ações novas da abertura de capital: a fatia `offer_share` do total com elas,
    depois de um ano de lucro."""
    if (
        not rules.opens_capital
        or state.listed
        or state.closed_months < rules.offer_after_months
        or state.yearly_profit <= 0
    ):
        return Decimal(0)
    size = state.shares * rules.offer_share / (1 - rules.offer_share)
    return size.to_integral_value(ROUND_FLOOR)


def _closes_factory(state: ManagerState) -> bool:
    """Fecha uma fábrica quando há mais de uma e, em meio ano, a venda coube com folga nas
    outras: o que vendeu por mês, em média, não passa de quatro quintos do que elas
    produzem."""
    months = state.history[-CLOSE_AFTER_MONTHS:]
    if state.ready_factories < 2 or len(months) < CLOSE_AFTER_MONTHS:
        return False
    average = sum(month.sold for month in months) / len(months)
    others = (state.ready_factories - 1) * state.costs.factory_capacity
    return average <= others * Decimal("0.8")


def accepts_purchase(
    sector: CompanySector,
    price: Decimal,
    units_per_month: int,
    capacity: int,
    economy: Economy,
) -> bool:
    """O comprador aceita o contrato que sai mais barato que o fornecedor do computador, até
    o material que as fábricas gastam cheias."""
    need = material_ratio(sector) * capacity
    return price < computer_supply_price(economy) and units_per_month <= need


def accepts_supply(
    price: Decimal, units_per_month: int, spare_capacity: int, economy: Economy
) -> bool:
    """O fornecedor aceita o contrato que paga pelo menos o preço de mercado, que é o que
    ele receberia vendendo as mesmas unidades, até o que a fábrica produz além do que o
    mercado leva."""
    return price >= market_price(economy) and 0 < units_per_month <= spare_capacity
