"""A política do banqueiro bot: uma função do estado do banco na virada do mês para as
decisões dele. O pregão e o script de calibração usam a mesma."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_FLOOR, Decimal

from backend.core.dto.bank import BankCaptureDTO, BankLendingLimit
from backend.core.enum import BankCreditLine, BankProduct, CreditGrade
from backend.core.money import CENT
from backend.features.banks.balance import Cell
from backend.features.banks.rules import (
    BACKING_LINE,
    BANKER,
    LINES,
    PRODUCTS,
    BankerRules,
)

# A taxa do título com casas que a captação aceita
RATE_STEP = Decimal("0.0001")


@dataclass(frozen=True)
class BankerState:
    """O que o dono vê na virada do mês."""

    # Nulo no banco sem crédito
    basel: Decimal | None
    equity: Decimal
    risk_assets: Decimal
    # O caixa que sobra para emprestar (`day.unreserved_cash`); negativo quando falta
    spare_cash: Decimal
    # O que o banco deve em CDB de liquidez diária
    daily_deposits: Decimal
    # Quanto de LCI e de LCA ainda cabe no crédito que as lastreia
    backing_room: Mapping[BankProduct, Decimal]
    # O crédito novo que o público pede no mês, por linha e nota
    demand: Mapping[Cell, Decimal]
    # Quanto o público traz no mês em cada título, à taxa de hoje
    public_offer: Mapping[BankProduct, Decimal]
    unemployment: Decimal
    unemployment_year_ago: Decimal
    # A taxa de hoje de cada título, em fração do CDI
    rates: Mapping[BankProduct, Decimal]
    # O que prendeu o crédito no último pregão
    limit: BankLendingLimit | None
    # O caixa livre do dono, o capital mínimo da sala e o preço da ação
    owner_cash: Decimal
    minimum_capital: Decimal
    share_price: Decimal | None
    # Os meses fechados e o lucro somado dos últimos doze
    closed_months: int
    yearly_profit: Decimal
    # As ações em circulação e se o banco já está na bolsa
    shares: Decimal
    listed: bool
    # Os meses desde a última venda de ações novas (abertura ou emissão), e se não há
    # oferta, recompra nem votação de troca de dono que segure uma emissão
    months_since_sale: int
    can_issue: bool


@dataclass(frozen=True)
class BankerDecision:
    capture: dict[BankProduct, BankCaptureDTO]
    grades: dict[CreditGrade, Decimal]
    lines: dict[BankCreditLine, Decimal]
    target_basel: Decimal
    cash_reserve: Decimal
    payout: Decimal
    # O aporte do dono; zero quando ele não aporta
    contribution: Decimal
    # As ações novas da oferta de abertura e as da emissão; zero quando o banco não vende
    offer: Decimal
    issuance: Decimal


def decide(state: BankerState, rules: BankerRules = BANKER) -> BankerDecision:
    """
    Mira um índice acima do mínimo. O desemprego escolhe as notas; o índice abaixo da meta
    segura o lucro e, bem abaixo, pede aporte; o caixa sobe ou desce a taxa da captação, e o
    crédito que cabe diz quanto captar. Um ano de lucro abre o capital; na bolsa, o dinheiro
    novo vem de emissão, quando falta dinheiro para o crédito.
    """
    worsening = (
        state.unemployment > state.unemployment_year_ago + rules.unemployment_rise
    )
    careful = state.unemployment > rules.high_unemployment or worsening
    grades = dict(rules.safe_grades if careful else rules.normal_grades)
    lines = dict(rules.lines)
    short = state.basel is not None and state.basel < rules.target_basel

    if short:
        payout = Decimal(0)
    elif state.limit == "demand":
        payout = Decimal(1)
    else:
        payout = rules.payout

    return BankerDecision(
        capture=_capture(state, rules, grades, lines),
        grades=grades,
        lines=lines,
        target_basel=rules.target_basel,
        cash_reserve=rules.cash_reserve,
        payout=payout,
        contribution=_contribution(state, rules),
        offer=_offer(state, rules),
        issuance=_issuance(state, rules),
    )


def _rates(
    state: BankerState, rules: BankerRules, short: bool
) -> dict[BankProduct, Decimal]:
    """Se o público traz menos do que o crédito pede, paga mais; com o dobro da reserva
    parado, paga menos."""
    step = Decimal(0)
    if short:
        step = rules.rate_step
    elif state.spare_cash > rules.cash_reserve * state.daily_deposits:
        step = -rules.rate_step
    return {
        product: min(
            max(state.rates[product] + step, rules.rate_floor[product]),
            rules.rate_ceiling[product],
        ).quantize(RATE_STEP)
        for product in PRODUCTS
    }


def _wanted_credit(
    state: BankerState,
    rules: BankerRules,
    grades: Mapping[CreditGrade, Decimal],
    lines: Mapping[BankCreditLine, Decimal],
) -> Decimal:
    """O crédito novo do mês: o que cabe na meta de Basileia, até o que o público pede."""
    weight = sum(
        (share * LINES[line].risk_weight for line, share in lines.items()), Decimal(0)
    )
    room = max(Decimal(0), state.equity / rules.target_basel - state.risk_assets)
    amount = room / weight
    return sum(
        (
            min(
                amount * line_share * grade_share,
                state.demand.get((line, grade), Decimal(0)),
            )
            for line, line_share in lines.items()
            for grade, grade_share in grades.items()
        ),
        Decimal(0),
    )


def _capture(
    state: BankerState,
    rules: BankerRules,
    grades: Mapping[CreditGrade, Decimal],
    lines: Mapping[BankCreditLine, Decimal],
) -> dict[BankProduct, BankCaptureDTO]:
    """Capta o que o crédito do mês pede além do caixa que sobra: primeiro LCI e LCA, até o
    crédito que as lastreia, depois os CDBs, um cobrindo o que o outro não atrai."""
    wanted = max(
        Decimal(0), _wanted_credit(state, rules, grades, lines) - state.spare_cash
    )
    need = wanted
    # O título que o público está sacando não traz nada
    offer = {
        product: max(Decimal(0), amount)
        for product, amount in state.public_offer.items()
    }
    volumes: dict[BankProduct, Decimal] = {}
    for product in BACKING_LINE:
        volumes[product] = max(
            Decimal(0), min(need, state.backing_room[product], offer[product])
        )
        need -= volumes[product]
    daily_offer = offer[BankProduct.DAILY_CDB]
    daily = min(need * rules.daily_share, daily_offer)
    term = min(need - daily, offer[BankProduct.TERM_CDB])
    volumes[BankProduct.TERM_CDB] = term
    volumes[BankProduct.DAILY_CDB] = min(need - term, daily_offer)

    short = need - term - volumes[BankProduct.DAILY_CDB] > wanted * rules.short_capture
    rates = _rates(state, rules, short)
    capture: dict[BankProduct, BankCaptureDTO] = {}
    for product in PRODUCTS:
        volume = volumes[product].quantize(CENT, ROUND_DOWN)
        capture[product] = BankCaptureDTO(
            enabled=volume > 0, rate=rates[product], monthly_volume=volume
        )
    return capture


def _contribution(state: BankerState, rules: BankerRules) -> Decimal:
    """O que o dono aporta para o índice voltar à meta, até o caixa dele e o teto do mês."""
    price = state.share_price
    # Na bolsa o banco levanta capital por emissão
    if state.listed or state.basel is None or state.basel >= rules.contribute_below:
        return Decimal(0)
    gap = rules.target_basel * state.risk_assets - state.equity
    amount = min(
        gap, state.owner_cash, rules.contribution_cap * state.minimum_capital
    ).quantize(CENT, ROUND_DOWN)
    # Um aporte compra pelo menos uma ação
    return amount if price is not None and amount >= price > 0 else Decimal(0)


def _offer(state: BankerState, rules: BankerRules) -> Decimal:
    """As ações novas da abertura de capital: a fatia `offer_share` do total com elas."""
    if (
        state.listed
        or state.closed_months < rules.offer_after_months
        or state.yearly_profit <= 0
    ):
        return Decimal(0)
    size = state.shares * rules.offer_share / (1 - rules.offer_share)
    return size.to_integral_value(ROUND_FLOOR)


def _issuance(state: BankerState, rules: BankerRules) -> Decimal:
    """As ações novas da emissão, que sai quando falta dinheiro para o crédito, de
    capital ou de caixa: ela traz os dois. Faltando procura, o dinheiro novo ficaria
    parado."""
    if (
        not state.listed
        or not state.can_issue
        or state.limit not in ("basel", "cash")
        or state.months_since_sale < rules.issuance_interval_months
    ):
        return Decimal(0)
    return (state.shares * rules.issuance_share).to_integral_value(ROUND_FLOOR)
