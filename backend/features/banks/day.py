"""A conta de um pregão e de uma virada de mês de um banco. As funções recebem o balanço e
devolvem o novo com o que o caixa movimenta: quem chama move o dinheiro."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal

from backend.core.dto.bank import (
    BankCellDTO,
    BankDepositDTO,
    BankLendingLimit,
    BankMonthTotalsDTO,
    BankPlanDTO,
    BankPlayerReserveDTO,
    BankStateDTO,
)
from backend.core.enum import BankCreditLine, BankProduct, CreditGrade
from backend.core.money import CENT
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.rates import period_rate
from backend.features.banks.balance import (
    BankBalance,
    Cell,
    due_at_turn,
    month_result,
    month_tax,
)
from backend.features.banks.rules import (
    BOOM_GDP_SPAN,
    BOOM_RELIEF,
    BOOM_UNEMPLOYMENT_SPAN,
    GRADE_SPREAD,
    GRADES,
    LINES,
    OPERATING_COST,
    PEAK_GDP,
    PEAK_UNEMPLOYMENT,
    PRODUCTS,
    SESSIONS_PER_MONTH,
    UNEMPLOYMENT_WEIGHT,
    WRITE_OFF_MONTHS,
)
from backend.features.economy.growth import NEUTRAL_UNEMPLOYMENT, TREND
from backend.features.ventures.room_money import STORED

# O teto do calote ao ano
MAX_YEARLY_DEFAULT = Decimal("0.95")


@dataclass(frozen=True)
class Rates:
    """A SELIC e o CDI de um pregão."""

    # Ao ano, a base da taxa do crédito
    selic: Decimal
    # O que a SELIC e o CDI rendem no pregão
    selic_day: Decimal
    cdi_day: Decimal


@dataclass(frozen=True)
class DayFlows:
    """O caixa que os juros, o custo e a amortização do pregão movimentam."""

    interest: Decimal
    operating_cost: Decimal
    repaid: Decimal


@dataclass(frozen=True)
class MonthClose:
    """O fechamento de um mês: o balanço com o acumulador zerado, o mês que acabou e o caixa
    que o calote recuperado, os vencimentos e o imposto movimentam."""

    state: BankStateDTO
    totals: BankMonthTotalsDTO
    recovered: Decimal
    matured: Decimal
    profit: Decimal
    tax: Decimal


@dataclass(frozen=True)
class CreditWish:
    """O crédito que o banco quer dar no pregão, por célula, e o que cada limite deixaria."""

    cells: dict[Cell, Decimal]
    by_capital: Decimal
    by_cash: Decimal

    @property
    def total(self) -> Decimal:
        return sum(self.cells.values(), Decimal(0))

    def limit(self, granted: Decimal) -> BankLendingLimit:
        """O que prendeu o crédito: a procura, quando o público levou menos que o desejado."""
        if granted < self.total.quantize(CENT, ROUND_DOWN):
            return "demand"
        return "basel" if self.by_capital <= self.by_cash else "cash"


def _money(value: Decimal) -> Decimal:
    return value.quantize(STORED)


def _clamp(value: Decimal) -> Decimal:
    return max(Decimal(0), min(Decimal(1), value))


def session_share(monthly_share: Decimal) -> Decimal:
    """A fração de um pregão que, repetida pelos pregões do mês, tira `monthly_share` do saldo."""
    return -period_rate(-monthly_share, SESSIONS_PER_MONTH)


def recession_force(unemployment: Decimal, gdp: Decimal) -> Decimal:
    """A força da recessão, de 0 (economia normal) a 1 (o pico do desemprego e da queda do
    PIB de 12 meses), pesando mais o desemprego."""
    jobless = _clamp(
        (unemployment - NEUTRAL_UNEMPLOYMENT)
        / (PEAK_UNEMPLOYMENT - NEUTRAL_UNEMPLOYMENT)
    )
    slump = _clamp((TREND - gdp) / (TREND - PEAK_GDP))
    return UNEMPLOYMENT_WEIGHT * jobless + (1 - UNEMPLOYMENT_WEIGHT) * slump


def default_multipliers(
    unemployment: Decimal, gdp: Decimal
) -> dict[CreditGrade, Decimal]:
    """Quantas vezes o calote normal de cada nota vale nesta economia: a recessão o leva ao
    pico da nota e a bonança o reduz."""
    recession = recession_force(unemployment, gdp)
    low = _clamp((NEUTRAL_UNEMPLOYMENT - unemployment) / BOOM_UNEMPLOYMENT_SPAN)
    fast = _clamp((gdp - TREND) / BOOM_GDP_SPAN)
    boom = low * fast * (1 - recession)
    return {
        grade: 1 + (rule.recession_peak - 1) * recession - BOOM_RELIEF * boom
        for grade, rule in GRADES.items()
    }


def credit_rate(line: BankCreditLine, grade: CreditGrade, selic: Decimal) -> Decimal:
    """Os juros ao ano que uma linha cobra de uma nota."""
    return selic + GRADE_SPREAD[grade] * LINES[line].spread_factor


def default_rate(
    line: BankCreditLine, grade: CreditGrade, multiplier: Decimal
) -> Decimal:
    """O calote ao ano de uma linha a uma nota."""
    yearly = GRADES[grade].default_rate * LINES[line].default_factor * multiplier
    return min(yearly, MAX_YEARLY_DEFAULT)


def cells_of(state: BankStateDTO) -> dict[Cell, BankCellDTO]:
    return {(cell.line, cell.grade): cell for cell in state.cells}


def deposits_of(state: BankStateDTO) -> dict[BankProduct, BankDepositDTO]:
    return {deposit.product: deposit for deposit in state.deposits}


def accrue_day(
    state: BankStateDTO,
    cash: Decimal,
    rates: Rates,
    multipliers: Mapping[CreditGrade, Decimal],
) -> tuple[BankStateDTO, DayFlows]:
    """Os juros recebidos do crédito e do caixa, o custo de operar, os juros do público, o
    calote e a amortização de um pregão, nessa ordem e sobre o saldo da abertura."""
    interest = Decimal(0)
    cost = Decimal(0)
    repaid = Decimal(0)
    cells: list[BankCellDTO] = []
    for cell in state.cells:
        current = cell.current
        rate = period_rate(
            credit_rate(cell.line, cell.grade, rates.selic), BUSINESS_DAYS_PER_YEAR
        )
        interest += _money(current * rate)
        cost += _money(current * period_rate(OPERATING_COST, BUSINESS_DAYS_PER_YEAR))
        yearly = default_rate(cell.line, cell.grade, multipliers[cell.grade])
        defaulted = _money(current * -period_rate(-yearly, BUSINESS_DAYS_PER_YEAR))
        term = LINES[cell.line].term_months
        paid = _money((current - defaulted) * session_share(Decimal(1) / term))
        repaid += paid
        overdue = list(cell.overdue) or [Decimal(0)] * (WRITE_OFF_MONTHS + 1)
        overdue[-1] += defaulted
        cells.append(
            cell.model_copy(
                update={"current": current - defaulted - paid, "overdue": overdue}
            )
        )

    public_interest = Decimal(0)
    deposits: list[BankDepositDTO] = []
    for deposit in state.deposits:
        earned = _money(deposit.balance * deposit.rate * rates.cdi_day)
        public_interest += earned
        deposits.append(
            deposit.model_copy(update={"balance": deposit.balance + earned})
        )

    cash_interest = _money(max(cash, Decimal(0)) * rates.selic_day)
    month = state.month
    month = month.model_copy(
        update={
            "interest_income": month.interest_income + interest,
            "cash_interest": month.cash_interest + cash_interest,
            "operating_cost": month.operating_cost + cost,
            "deposit_interest": month.deposit_interest + public_interest,
        }
    )
    state = state.model_copy(
        update={"cells": cells, "deposits": deposits, "month": month}
    )
    return state, DayFlows(interest + cash_interest, cost, repaid)


def close_month(state: BankStateDTO) -> MonthClose:
    """A virada do mês: o atrasado envelhece e o mais antigo vira perda, menos o que se
    recupera; vence a fração de um mês de cada título com prazo; e o resultado paga imposto."""
    recovered = Decimal(0)
    losses = Decimal(0)
    cells: list[BankCellDTO] = []
    for cell in state.cells:
        overdue = list(cell.overdue) or [Decimal(0)] * (WRITE_OFF_MONTHS + 1)
        written = overdue[0]
        back = _money(written * LINES[cell.line].recovery)
        recovered += back
        losses += written - back
        cells.append(cell.model_copy(update={"overdue": [*overdue[1:], Decimal(0)]}))

    matured = Decimal(0)
    deposits: list[BankDepositDTO] = []
    for deposit in state.deposits:
        due = due_at_turn(deposit.product, deposit.balance)
        matured += due
        deposits.append(deposit.model_copy(update={"balance": deposit.balance - due}))

    totals = state.month.model_copy(update={"losses": state.month.losses + losses})
    profit = month_result(totals)
    tax, tax_loss = month_tax(profit, state.tax_loss)
    closed = state.model_copy(
        update={
            "cells": cells,
            "deposits": deposits,
            "tax_loss": tax_loss,
            "month": BankMonthTotalsDTO(),
        }
    )
    return MonthClose(closed, totals, recovered, matured, profit, tax)


def player_reserve_target(balance: BankBalance, plan: BankPlanDTO) -> Decimal:
    """O caixa que o plano reserva a quem joga: a parte do patrimônio menos o que eles já
    devem, porque o saldo emprestado consome a reserva. Sem o empréstimo ligado, nada."""
    if not plan.lend_to_players:
        return Decimal(0)
    wanted = plan.player_reserve * balance.equity - balance.player_loans
    return max(Decimal(0), wanted)


def player_reserve_status(
    balance: BankBalance, plan: BankPlanDTO, daily_cdb: Decimal, maturing: Decimal
) -> BankPlayerReserveDTO:
    """Quanto da reserva o caixa já cobre, depois do que tem outro destino, e quanto falta."""
    target = player_reserve_target(balance, plan).quantize(CENT, ROUND_DOWN)
    above = max(Decimal(0), unreserved_cash(balance, plan, daily_cdb, maturing))
    cash = min(target, above.quantize(CENT, ROUND_DOWN))
    return BankPlayerReserveDTO(cash=cash, missing=target - cash)


def payout_amount(
    close: MonthClose,
    balance: BankBalance,
    plan: BankPlanDTO,
    daily_cdb: Decimal,
    maturing: Decimal,
) -> Decimal:
    """Quanto o dono tira do lucro do mês: a parte que ele escolheu, até onde o caixa acima do
    guardado e a Basileia mínima deixam. O guardado é o do plano mais o dos títulos de jogador
    que vencem em breve (`maturing`). `balance` é o de depois do imposto."""
    wanted = (close.profit - close.tax) * plan.payout
    spare_cash = (
        balance.free_cash
        - plan.cash_reserve * daily_cdb
        - maturing
        - player_reserve_target(balance, plan)
    )
    paid = max(Decimal(0), min(wanted, spare_cash, balance.spare_equity - balance.held))
    return paid.quantize(CENT, ROUND_DOWN)


def reserved_cash(
    balance: BankBalance, plan: BankPlanDTO, daily_cdb: Decimal
) -> Decimal:
    """O caixa que o crédito novo deixa no banco: a parte da liquidez diária que o plano guarda
    para saques e a conta da próxima virada do mês."""
    return plan.cash_reserve * daily_cdb + balance.turn_bill


def unreserved_cash(
    balance: BankBalance, plan: BankPlanDTO, daily_cdb: Decimal, maturing: Decimal
) -> Decimal:
    """O caixa que sobra para emprestar, ao público ou a quem joga, depois de `reserved_cash` e
    dos títulos de jogador que vencem em breve (`maturing`); negativo quando falta."""
    return balance.free_cash - reserved_cash(balance, plan, daily_cdb) - maturing


def credit_wish(
    balance: BankBalance, plan: BankPlanDTO, daily_cdb: Decimal, maturing: Decimal
) -> CreditWish:
    """O crédito novo que cabe na Basileia mirada e no caixa livre, repartido pelas notas e
    linhas do plano. O banco abaixo do mínimo não empresta, e a reserva de quem joga sai antes
    do que resta no caixa."""
    weight = sum(
        (share * LINES[line].risk_weight for line, share in plan.lines.items()),
        Decimal(0),
    )
    # O caixa preso na recompra é capital que vai sair: não sustenta crédito novo
    room = (balance.equity - balance.held) / plan.target_basel - balance.risk_assets
    by_capital = (
        max(Decimal(0), room) / weight if balance.healthy and weight > 0 else Decimal(0)
    )
    by_cash = max(
        Decimal(0),
        unreserved_cash(balance, plan, daily_cdb, maturing)
        - player_reserve_target(balance, plan),
    )
    amount = min(by_capital, by_cash)
    cells = {
        (line, grade): (amount * line_share * grade_share).quantize(STORED, ROUND_DOWN)
        for line, line_share in plan.lines.items()
        for grade, grade_share in plan.grades.items()
        if line_share > 0 and grade_share > 0
    }
    return CreditWish(cells, by_capital, by_cash)


def lend(state: BankStateDTO, granted: Mapping[Cell, Decimal]) -> BankStateDTO:
    """Soma o crédito dado ao saldo de cada célula e ao mês."""
    cells = cells_of(state)
    total = Decimal(0)
    for (line, grade), amount in granted.items():
        if amount <= 0:
            continue
        total += amount
        cell = cells.get((line, grade)) or BankCellDTO(line=line, grade=grade)
        cells[(line, grade)] = cell.model_copy(
            update={"current": cell.current + amount}
        )
    month = state.month.model_copy(update={"lent": state.month.lent + total})
    return state.model_copy(update={"cells": list(cells.values()), "month": month})


def deposit(
    state: BankStateDTO, product: BankProduct, rate: Decimal, amount: Decimal
) -> BankStateDTO:
    """O público aplica `amount` num título à taxa `rate`, ou saca quando é negativo.

    A liquidez diária paga a todos a taxa de agora; o título com prazo guarda a média das
    taxas contratadas.
    """
    deposits = deposits_of(state)
    held = deposits.get(product) or BankDepositDTO(product=product, rate=rate)
    balance = held.balance + amount
    if PRODUCTS[product].term_months is None:
        average = rate
    elif amount > 0:
        average = (held.balance * held.rate + amount * rate) / balance
    else:
        average = held.rate
    deposits[product] = held.model_copy(
        update={"balance": balance, "rate": average.quantize(STORED)}
    )
    month = state.month.model_copy(
        update={
            "raised": state.month.raised + max(amount, Decimal(0)),
            "withdrawn": state.month.withdrawn + max(-amount, Decimal(0)),
        }
    )
    return state.model_copy(
        update={"deposits": list(deposits.values()), "month": month}
    )
