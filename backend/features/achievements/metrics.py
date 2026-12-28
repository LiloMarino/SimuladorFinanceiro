"""
Medidas do jogador que as conquistas usam. Uma métrica é um número calculado a partir
da partida; várias conquistas podem apontar para a mesma, com metas diferentes.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from enum import Enum
from functools import cached_property
from typing import assert_never

from backend.core import administrator, repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.profession import AdministratorState
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import (
    CashflowEventType,
    EquityEventType,
    GameType,
    OrderType,
    PlayerGrouping,
    Profession,
    ProfessionAction,
    PropertyStatus,
)
from backend.core.exporter import LOCK_SAVED_DROP
from backend.core.freelancer import at_max_price
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.volatility import DailyReturns, daily_returns
from backend.core.welfare import course_concluded
from backend.features.achievements.company_facts import (
    NO_COMPANY_FACTS,
    CompanyFacts,
)
from backend.features.achievements.derivative_facts import (
    NO_FACTS,
    DerivativeFacts,
)
from backend.features.achievements.government_facts import (
    GovernmentFacts,
    government_facts,
)
from backend.features.economy.growth import stocks_drawdown
from backend.features.fixed_income import house_cdb
from backend.features.profession.public_servant import (
    PAY_OFF_DRAWDOWN,
    TAKE_DRAWDOWN,
)
from backend.features.statistics import returns, risk, score
from backend.features.variable_income.entities.position import Position
from backend.features.variable_income.income_tax import MonthlyTax
from backend.features.variable_income.price_impact import (
    AVERAGE_VOLUME_WINDOW,
    impact,
)

ZERO = Decimal(0)
ONE = Decimal(1)

# Queda do Ibovespa, a partir do pico, que conta como "queda" e como "tempestade"
DOWNTURN_DEPTH = Decimal("0.20")
STORM_DEPTH = Decimal("0.30")
# Caixa abaixo desta fração do patrimônio conta como tudo investido
FULLY_INVESTED_CASH_SHARE = Decimal("0.01")
# Deslocamento do preço, em fração, a partir do qual a ordem do jogador "mexeu no mercado"
MARKET_MOVE = 0.005
# Quem tem cota do fundo conta como fã quando são pelo menos tantos; a Faria Limer pede o mesmo
POPULAR_FUND_HOLDERS = 3
# Perda da cota, a partir do pico, que a conquista "do fundo do poço" exige
ROCK_BOTTOM_DEPTH = Decimal("0.50")
# Dias corridos lidos para trás ao procurar a ordem que moveu o preço: cobrem o intervalo
# entre o dia da ordem e o pregão em que o avaliador a vê
MARKET_MOVE_LOOKBACK_DAYS = 7
# O mês de hora extra do CLT conta em blocos de 30 dias
OVERTIME_MONTH_DAYS = 30
# O corte forçado da chamada de margem: o jogo fechou a operação inteira
FORCED_CUT_TYPES = (
    CashflowEventType.LEVERAGE_FORCED_SALE,
    CashflowEventType.LEVERAGE_FORCED_BUYBACK,
)


class Trigger(Enum):
    """
    Quando a métrica é calculada. O custo de avaliar cresce com as métricas de cada
    gatilho, não com o número de conquistas.
    """

    # Todo pregão, só com o snapshot do dia
    TICK = "TICK"
    # No pregão em que o jogador deu ordens, que são os eventos novos
    ORDER = "ORDER"
    # Na virada do mês, sobre o histórico inteiro
    MONTH = "MONTH"
    # Quando a partida acaba
    MATCH_END = "MATCH_END"


@dataclass(frozen=True)
class MatchResult:
    """Como a partida terminou, para as métricas do gatilho `MATCH_END`."""

    # Quem venceu: em equipes, todos os membros da equipe vencedora
    winners: frozenset[int]
    players_count: int
    # A partida acabou porque alguém chegou à meta, e não pela data final
    ended_by_goal: bool


# Contexto fora do fim da partida: ninguém venceu ainda
NO_MATCH = MatchResult(winners=frozenset(), players_count=0, ended_by_goal=False)


def no_income_tax(_player_id: int) -> list[MonthlyTax]:
    return []


def no_market_end() -> date | None:
    return None


def no_starting_cash(_player_id: int) -> Decimal:
    return ZERO


def never(_player_id: int) -> bool:
    return False


def no_derivative_facts(_player_id: int) -> DerivativeFacts:
    return NO_FACTS


def no_company_facts(_player_id: int) -> CompanyFacts:
    return NO_COMPANY_FACTS


def read_government_facts(simulation_id: int, _day: date) -> dict[int, GovernmentFacts]:
    return government_facts(simulation_id)


@dataclass(frozen=True)
class Sources:
    """Leituras que dependem da partida em andamento e valem para todos os jogadores."""

    # Apuração mensal do IR de uma carteira, como o motor a calcula
    income_tax: Callable[[int], list[MonthlyTax]] = no_income_tax
    # Último pregão com dado real; None sem mercado real
    market_real_end: Callable[[], date | None] = no_market_end
    # O capital com que uma carteira abriu: cada jogador entra com o dele
    starting_cash: Callable[[int], Decimal] = no_starting_cash
    # Os marcos políticos de cada jogador da partida no pregão `day`
    government_facts: Callable[[int, date], dict[int, GovernmentFacts]] = (
        read_government_facts
    )
    # Se o banco do jogador é o 1º do ranking de crédito, acima do maior bancão
    tops_bank_ranking: Callable[[int], bool] = never
    # Se o banco do jogador atravessou inteira uma recessão com a Basileia em dia
    passed_stress_test: Callable[[int], bool] = never
    # Os marcos do jogador com opções e contratos futuros
    derivative_facts: Callable[[int], DerivativeFacts] = no_derivative_facts
    # Os marcos do jogador com as empresas que fundou
    company_facts: Callable[[int], CompanyFacts] = no_company_facts


NO_SOURCES = Sources()


@dataclass(eq=False)
class Context:
    """O jogador no pregão avaliado; o que as métricas lêem do banco é lido uma vez."""

    user_id: int
    settings: SimulationDTO
    snapshot: SnapshotDTO
    match: MatchResult = NO_MATCH
    sources: Sources = NO_SOURCES
    _values: dict[str, Decimal] = field(default_factory=dict)

    @property
    def player_id(self) -> int:
        return self.snapshot.player_id

    @property
    def today(self) -> date:
        return self.snapshot.snapshot_date

    @cached_property
    def history(self) -> list[PatrimonialHistoryDTO]:
        return repository.portfolio.get_patrimonial_history(
            self.settings.id, self.player_id
        )

    @cached_property
    def days(self) -> DailyReturns:
        return daily_returns(self.history)

    @cached_property
    def won(self) -> bool:
        return self.user_id in self.match.winners

    @cached_property
    def won_against_others(self) -> bool:
        """Venceu com pelo menos mais um jogador na partida."""
        return self.won and self.match.players_count >= 2

    @cached_property
    def government(self) -> GovernmentFacts:
        """Os marcos políticos do jogador; vazios sem a expansão de governo ligada."""
        if not self.settings.government_enabled:
            return GovernmentFacts()
        facts = self.sources.government_facts(self.settings.id, self.today)
        return facts.get(self.player_id, GovernmentFacts())

    def buy_dates(self) -> list[date]:
        return repository.achievements.equity_order_dates(
            self.settings.id, self.player_id, EquityEventType.BUY
        )

    def sell_dates(self) -> list[date]:
        return repository.achievements.equity_order_dates(
            self.settings.id, self.player_id, EquityEventType.SELL
        )

    def value(self, name: str) -> Decimal:
        """Valor da métrica `name` neste contexto."""
        if name not in self._values:
            self._values[name] = METRICS[name].compute(self)
        return self._values[name]


@dataclass(frozen=True)
class Metric:
    name: str
    when: Trigger
    compute: Callable[[Context], Decimal]


METRICS: dict[str, Metric] = {}


def metric(name: str, when: Trigger):
    """Registra a função como a métrica `name`, calculada no gatilho `when`."""

    def register(compute: Callable[[Context], Decimal]):
        METRICS[name] = Metric(name, when, compute)
        return compute

    return register


def _flag(condition: bool) -> Decimal:
    return ONE if condition else ZERO


# --------------------------------------------------
# TICK: só o snapshot do dia
# --------------------------------------------------


@metric("networth", Trigger.TICK)
def networth(ctx: Context) -> Decimal:
    return ctx.snapshot.total_networth


@metric("capital_multiple", Trigger.TICK)
def capital_multiple(ctx: Context) -> Decimal:
    """Quantas vezes o patrimônio é o que o jogador colocou: saldo inicial mais aportes."""
    provided = (
        ctx.sources.starting_cash(ctx.player_id) + ctx.snapshot.total_contribution
    )
    return ctx.snapshot.total_networth / provided if provided > 0 else ZERO


@metric("fully_invested", Trigger.TICK)
def fully_invested(ctx: Context) -> Decimal:
    snap = ctx.snapshot
    invested = snap.total_equity + snap.total_fixed
    return _flag(
        snap.total_networth > 0
        and invested > 0
        and 0 <= snap.total_cash < snap.total_networth * FULLY_INVESTED_CASH_SHARE
    )


@metric("beyond_horizon", Trigger.TICK)
def beyond_horizon(ctx: Context) -> Decimal:
    """Hoje está depois do último pregão com dado real: o mercado daqui em diante é gerado."""
    real_end = ctx.sources.market_real_end()
    return _flag(real_end is not None and ctx.today > real_end)


@metric("candle_challenge_hits", Trigger.TICK)
def candle_challenge_hits(ctx: Context) -> Decimal:
    """Acertos do jogador no desafio da vela do lobby, somando todas as rodadas."""
    return Decimal(repository.candle_challenge.total_hits(ctx.user_id))


@metric("candle_challenge_best_streak", Trigger.TICK)
def candle_challenge_best_streak(ctx: Context) -> Decimal:
    """A maior sequência de acertos do jogador numa rodada solo do desafio da vela."""
    return Decimal(repository.candle_challenge.record(ctx.user_id)[0])


@metric("debt_above_networth", Trigger.TICK)
def debt_above_networth(ctx: Context) -> Decimal:
    """A dívida de empréstimos passa do patrimônio."""
    debt = ctx.snapshot.total_debt
    return _flag(debt > 0 and debt > ctx.snapshot.total_networth)


# --------------------------------------------------
# ORDER: os eventos da partida
# --------------------------------------------------


@metric("equity_buys", Trigger.ORDER)
def equity_buys(ctx: Context) -> Decimal:
    return Decimal(
        repository.achievements.equity_orders(
            ctx.settings.id, ctx.player_id, EquityEventType.BUY
        )
    )


@metric("equity_sells", Trigger.ORDER)
def equity_sells(ctx: Context) -> Decimal:
    return Decimal(
        repository.achievements.equity_orders(
            ctx.settings.id, ctx.player_id, EquityEventType.SELL
        )
    )


@metric("fixed_income_buys", Trigger.ORDER)
def fixed_income_buys(ctx: Context) -> Decimal:
    return Decimal(
        repository.achievements.fixed_income_buys(ctx.settings.id, ctx.player_id)
    )


@metric("order_count", Trigger.ORDER)
def order_count(ctx: Context) -> Decimal:
    equity = repository.achievements.equity_orders(ctx.settings.id, ctx.player_id, None)
    return Decimal(equity) + ctx.value("fixed_income_buys")


@metric("held_assets", Trigger.ORDER)
def held_assets(ctx: Context) -> Decimal:
    return Decimal(repository.achievements.held_assets(ctx.settings.id, ctx.player_id))


@metric("held_sectors", Trigger.ORDER)
def held_sectors(ctx: Context) -> Decimal:
    return Decimal(repository.achievements.held_sectors(ctx.settings.id, ctx.player_id))


@metric("day_traded", Trigger.ORDER)
def day_traded(ctx: Context) -> Decimal:
    return _flag(
        repository.achievements.day_traded_assets(ctx.settings.id, ctx.player_id) > 0
    )


@metric("moved_market", Trigger.ORDER)
def moved_market(ctx: Context) -> Decimal:
    """
    Uma ordem do jogador, sozinha, deslocou o preço de um ativo em `MARKET_MOVE` ou mais.
    O deslocamento é o do impacto de preço (quantidade líquida do dia sobre o volume
    médio), então só existe na partida com o impacto ligado.
    """
    settings = ctx.settings
    if not settings.price_impact_enabled:
        return ZERO
    since = ctx.today - timedelta(days=MARKET_MOVE_LOOKBACK_DAYS)
    for ticker, day, quantity in repository.achievements.equity_flows(
        settings.id, ctx.player_id, since
    ):
        average_volume = repository.stock.get_average_volume(
            ticker, day, AVERAGE_VOLUME_WINDOW, simulation_id=settings.id
        )
        if (
            abs(impact(quantity, average_volume, settings.price_impact_k))
            >= MARKET_MOVE
        ):
            return ONE
    return ZERO


@metric("limit_orders_filled", Trigger.ORDER)
def limit_orders_filled(ctx: Context) -> Decimal:
    """Execuções de ordem limitada, as imediatas e a perna de alvo da OCO incluídas."""
    return Decimal(
        repository.achievements.equity_orders_executed_as(
            ctx.settings.id, ctx.player_id, (OrderType.LIMIT,)
        )
    )


@metric("stop_orders_filled", Trigger.ORDER)
def stop_orders_filled(ctx: Context) -> Decimal:
    """Execuções de ordem stop, a perna de proteção da OCO incluída."""
    return Decimal(
        repository.achievements.equity_orders_executed_as(
            ctx.settings.id,
            ctx.player_id,
            (OrderType.STOP, OrderType.STOP_LIMIT),
        )
    )


@metric("short_sale_profit", Trigger.ORDER)
def short_sale_profit(ctx: Context) -> Decimal:
    """O maior ganho realizado numa venda a descoberto, do ciclo que abre vendido até zerar."""
    events = repository.portfolio.get_equity_events(ctx.settings.id, ctx.player_id)
    return max([*short_cycle_gains(events), ZERO])


def _apply_event(position: Position, event: EquityEventDTO) -> Decimal | None:
    """Aplica o evento na posição e devolve o ganho realizado, ou `None` quando o evento não abre nem fecha ciclo."""
    match event.event_type:
        case EquityEventType.BUY:
            return position.apply_buy(event.price, event.quantity)
        case EquityEventType.SELL | EquityEventType.FRACTION_SELL:
            return position.apply_sell(event.price, event.quantity)
        # A transferência e a fusão levam as ações com o custo, sem ganho
        case EquityEventType.TRANSFER_IN | EquityEventType.MERGE_IN:
            position.update_buy(event.price, event.quantity)
            return ZERO
        case EquityEventType.TRANSFER_OUT | EquityEventType.MERGE_OUT:
            position.update_sell(event.quantity)
            return ZERO
        case EquityEventType.SPLIT:
            position.update_split(event.quantity)
            return None
        case (
            EquityEventType.LENDING_ON
            | EquityEventType.LENDING_RETURN_REQUESTED
            | EquityEventType.LENDING_RETURNED
        ):
            return None
        case _:
            assert_never(event.event_type)


def margin_buy_gains(
    events: list[EquityEventDTO], loans: list[CashflowEventDTO]
) -> list[Decimal]:
    """O ganho realizado de cada compra com margem já fechada: do ciclo que abre comprado até a posição zerar, com empréstimo da margem tomado dentro dele."""
    borrowed_on: dict[str, list[date]] = {}
    for loan in loans:
        if (
            loan.event_type is CashflowEventType.LEVERAGE_LOAN_PROCEEDS
            and loan.ticker is not None
        ):
            borrowed_on.setdefault(loan.ticker, []).append(loan.event_date)
    positions: dict[str, Position] = {}
    opened_on: dict[str, date] = {}
    open_gain: dict[str, Decimal] = {}
    gains: list[Decimal] = []
    for event in events:
        position = positions.setdefault(event.ticker, Position(event.ticker))
        realized = _apply_event(position, event)
        if realized is None:
            continue
        if event.ticker in opened_on:
            open_gain[event.ticker] += realized
        elif position.size > 0:
            opened_on[event.ticker] = event.event_date
            open_gain[event.ticker] = ZERO
        if event.ticker in opened_on and position.size <= 0:
            start = opened_on.pop(event.ticker)
            gain = open_gain.pop(event.ticker)
            if any(
                start <= day <= event.event_date
                for day in borrowed_on.get(event.ticker, [])
            ):
                gains.append(gain)
    return gains


@metric("margin_buy_profit", Trigger.ORDER)
def margin_buy_profit(ctx: Context) -> Decimal:
    """O maior ganho realizado numa compra com margem fechada."""
    events = repository.portfolio.get_equity_events(ctx.settings.id, ctx.player_id)
    loans = repository.portfolio.get_leverage_events(ctx.settings.id, ctx.player_id)
    return max([*margin_buy_gains(events, loans), ZERO])


@metric("loan_paid_early", Trigger.ORDER)
def loan_paid_early(ctx: Context) -> Decimal:
    return _flag(
        repository.achievements.credit_payoffs(ctx.settings.id, ctx.player_id) > 0
    )


@metric("forced_cut", Trigger.ORDER)
def forced_cut(ctx: Context) -> Decimal:
    """A chamada de margem fechou a operação: o jogo vendeu ou recomprou à força."""
    return _flag(
        repository.achievements.cashflow_count(
            ctx.settings.id,
            ctx.player_id,
            (
                CashflowEventType.LEVERAGE_FORCED_SALE,
                CashflowEventType.LEVERAGE_FORCED_BUYBACK,
            ),
        )
        > 0
    )


@metric("overdraft_used", Trigger.ORDER)
def overdraft_used(ctx: Context) -> Decimal:
    """O caixa ficou negativo e pagou juro do cheque especial."""
    return _flag(
        repository.achievements.cashflow_count(
            ctx.settings.id, ctx.player_id, (CashflowEventType.OVERDRAFT_INTEREST,)
        )
        > 0
    )


@metric("doctorate_concluded", Trigger.ORDER)
def doctorate_concluded(ctx: Context) -> Decimal:
    return _flag(
        any(
            row.key == ProfessionAction.CONCLUDE_DOCTORATE.value
            for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id)
        )
    )


@metric("technical_course_concluded", Trigger.ORDER)
def technical_course_concluded(ctx: Context) -> Decimal:
    """O curso técnico do Auxílio fechou os 12 meses e o jogador virou CLT."""
    enrolled: date | None = None
    for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id):
        if row.key == ProfessionAction.ENROLL_COURSE.value:
            enrolled = row.day
        elif (
            row.key == Profession.CLT.value
            and enrolled is not None
            and course_concluded(enrolled, row.day)
        ):
            return ONE
    return ZERO


def short_cycle_gains(events: list[EquityEventDTO]) -> list[Decimal]:
    """O ganho realizado de cada venda a descoberto, da abertura vendida até a posição voltar a zero ou comprada."""
    positions: dict[str, Position] = {}
    open_gain: dict[str, Decimal] = {}
    gains: list[Decimal] = []
    for event in events:
        position = positions.setdefault(event.ticker, Position(event.ticker))
        realized = _apply_event(position, event)
        if realized is None:
            continue
        if event.ticker in open_gain:
            open_gain[event.ticker] += realized
        if position.is_short and event.ticker not in open_gain:
            open_gain[event.ticker] = ZERO
        if not position.is_short and event.ticker in open_gain:
            gains.append(open_gain.pop(event.ticker))
    return gains + list(open_gain.values())


# --------------------------------------------------
# MONTH: o histórico inteiro
# --------------------------------------------------


@metric("months_above_cdi", Trigger.MONTH)
def months_above_cdi(ctx: Context) -> Decimal:
    """Meses fechados seguidos, até o último, em que o jogador rendeu mais que o CDI."""
    current_month = ctx.today.replace(day=1)
    closed = [m for m in risk.monthly_returns(ctx.days) if m.month < current_month]
    streak = 0
    for month in reversed(closed):
        if month.value <= month.cdi:
            break
        streak += 1
    return Decimal(streak)


def _beat_ibov(window: list[PatrimonialHistoryDTO]) -> bool:
    """A cota do jogador subiu mais que o Ibovespa entre o primeiro e o último dia da janela."""
    ibov = returns.ibov_cumulative([h.snapshot_date for h in window])
    if not ibov:
        return False
    quota = returns.cumulative_returns(window, daily_returns(window))
    return quota[-1][1] > ibov[-1][1]


@metric("beat_ibov_year", Trigger.MONTH)
def beat_ibov_year(ctx: Context) -> Decimal:
    """Nos últimos 12 meses a cota do jogador subiu mais que o Ibovespa."""
    window = ctx.history[-(BUSINESS_DAYS_PER_YEAR + 1) :]
    if len(window) <= BUSINESS_DAYS_PER_YEAR:
        return ZERO
    return _flag(_beat_ibov(window))


@metric("beat_ibov_years_in_a_row", Trigger.MONTH)
def beat_ibov_years_in_a_row(ctx: Context) -> Decimal:
    """A maior sequência de anos da partida, contados do primeiro pregão em blocos de 252, em que a cota rendeu mais que o Ibovespa."""
    history = ctx.history
    best = streak = 0
    start = 0
    while start + BUSINESS_DAYS_PER_YEAR < len(history):
        window = history[start : start + BUSINESS_DAYS_PER_YEAR + 1]
        streak = streak + 1 if _beat_ibov(window) else 0
        best = max(best, streak)
        start += BUSINESS_DAYS_PER_YEAR
    return Decimal(best)


@metric("exempt_month", Trigger.MONTH)
def exempt_month(ctx: Context) -> Decimal:
    """Fechou um mês com ganho em ações isento, por vender abaixo do teto, e sem imposto."""
    current_month = (ctx.today.year, ctx.today.month)
    return _flag(
        any(
            (m.year, m.month) < current_month
            and m.stock_exempt_profit > 0
            and m.tax == 0
            for m in ctx.sources.income_tax(ctx.player_id)
        )
    )


@metric("overall_score", Trigger.MONTH)
def overall_score(ctx: Context) -> Decimal:
    """Nota geral do jogador hoje; zero antes dos pregões que a nota exige."""
    player_score = score.player_score(ctx.history)
    return player_score.total if player_score else ZERO


@metric("days_without_selling", Trigger.MONTH)
def days_without_selling(ctx: Context) -> Decimal:
    """Dias desde a última venda (ou a primeira compra, se nunca vendeu); 0 sem ter comprado."""
    buys = ctx.buy_dates()
    if not buys:
        return ZERO
    sells = ctx.sell_dates()
    since = max(buys[0], sells[-1]) if sells else buys[0]
    return Decimal((ctx.today - since).days)


@dataclass(frozen=True)
class Downturn:
    """Queda do Ibovespa: do pico até o fundo, e o dia em que passou da profundidade pedida."""

    peak: date
    reached: date
    trough: date
    depth: Decimal


def ibov_downturns(dates: list[date], depth: Decimal) -> list[Downturn]:
    """As quedas do Ibovespa de pelo menos `depth` (0.20 = 20%) a partir de um pico."""
    cumulative = returns.ibov_cumulative(dates)
    if not cumulative:
        return []

    found: list[Downturn] = []
    peak_day, peak = cumulative[0][0], 1 + cumulative[0][1]
    reached: date | None = None
    trough_day, trough = peak_day, peak
    for day, cum in cumulative[1:]:
        level = 1 + cum
        # Um novo pico fecha a queda anterior, se ela chegou à profundidade
        if level >= peak:
            if reached is not None:
                found.append(
                    Downturn(peak_day, reached, trough_day, (peak - trough) / peak)
                )
            peak_day, peak, reached = day, level, None
            trough_day, trough = day, level
            continue
        if level < trough:
            trough_day, trough = day, level
        if reached is None and (peak - level) / peak >= depth:
            reached = day
    if reached is not None:
        found.append(Downturn(peak_day, reached, trough_day, (peak - trough) / peak))
    return found


def _ibov_downturns(ctx: Context, depth: Decimal) -> list[Downturn]:
    return ibov_downturns([h.snapshot_date for h in ctx.history], depth)


@metric("held_through_downturn", Trigger.MONTH)
def held_through_downturn(ctx: Context) -> Decimal:
    """Tinha ações antes do pico de uma queda do Ibovespa e não vendeu nenhuma até o fundo."""
    buys, sells = ctx.buy_dates(), ctx.sell_dates()
    return _flag(
        any(
            buys
            and buys[0] <= d.peak
            and not any(d.peak <= sell <= d.trough for sell in sells)
            for d in _ibov_downturns(ctx, DOWNTURN_DEPTH)
        )
    )


@metric("bought_in_downturn", Trigger.MONTH)
def bought_in_downturn(ctx: Context) -> Decimal:
    buys = ctx.buy_dates()
    return _flag(
        any(
            d.reached <= buy <= d.trough
            for d in _ibov_downturns(ctx, DOWNTURN_DEPTH)
            for buy in buys
        )
    )


@metric("outperformed_storm", Trigger.MONTH)
def outperformed_storm(ctx: Context) -> Decimal:
    """Numa queda de 30% do Ibovespa, a cota do jogador caiu menos que o índice."""
    storms = _ibov_downturns(ctx, STORM_DEPTH)
    if not storms:
        return ZERO
    quota = {
        day: 1 + cum for day, cum in returns.cumulative_returns(ctx.history, ctx.days)
    }
    for storm in storms:
        if storm.peak not in quota or storm.trough not in quota:
            continue
        peak, trough = quota[storm.peak], quota[storm.trough]
        if (peak - trough) / peak < storm.depth:
            return ONE
    return ZERO


@metric("profit_12_months", Trigger.MONTH)
def profit_12_months(ctx: Context) -> Decimal:
    """O maior lucro da partida numa janela de até 12 meses: a variação do patrimônio menos os aportes feitos nela."""
    history = ctx.history
    best = ZERO
    for end, point in enumerate(history):
        base = history[max(0, end - BUSINESS_DAYS_PER_YEAR)]
        profit = (point.total_networth - base.total_networth) - (
            point.total_contribution - base.total_contribution
        )
        best = max(best, profit)
    return best


@metric("dividends_received", Trigger.MONTH)
def dividends_received(ctx: Context) -> Decimal:
    return repository.achievements.cashflow_total(
        ctx.settings.id, ctx.player_id, CashflowEventType.DIVIDEND
    )


@metric("senior_sectors", Trigger.MONTH)
def senior_sectors(ctx: Context) -> Decimal:
    """Setores em que o Administrador já tem a experiência de sênior; o recorde fica guardado mesmo que ele troque de profissão."""
    state = repository.profession.states(ctx.settings.id).get(ctx.player_id)
    if not isinstance(state, AdministratorState):
        return ZERO
    return Decimal(
        sum(
            1 for months in state.experience.values() if administrator.is_senior(months)
        )
    )


@metric("founded_bank", Trigger.MONTH)
def founded_bank(ctx: Context) -> Decimal:
    if not ctx.settings.bank_enabled:
        return ZERO
    return _flag(
        repository.achievements.founded_banks(ctx.settings.id, ctx.player_id) > 0
    )


@metric("tops_bank_ranking", Trigger.MONTH)
def tops_bank_ranking(ctx: Context) -> Decimal:
    return _flag(ctx.sources.tops_bank_ranking(ctx.player_id))


@metric("bank_stress_test", Trigger.MONTH)
def bank_stress_test(ctx: Context) -> Decimal:
    return _flag(ctx.sources.passed_stress_test(ctx.player_id))


def _company_facts(ctx: Context) -> CompanyFacts:
    """Os marcos das empresas do jogador, só numa partida com a expansão ligada."""
    if not ctx.settings.company_enabled:
        return NO_COMPANY_FACTS
    return ctx.sources.company_facts(ctx.player_id)


@metric("founded_company", Trigger.MONTH)
def founded_company(ctx: Context) -> Decimal:
    return _flag(_company_facts(ctx).founded)


@metric("company_lead_streak", Trigger.MONTH)
def company_lead_streak(ctx: Context) -> Decimal:
    """A maior sequência de meses fechados com a empresa em 1º no ranking do setor."""
    return Decimal(_company_facts(ctx).lead_streak)


@metric("company_recession_profit", Trigger.MONTH)
def company_recession_profit(ctx: Context) -> Decimal:
    return _flag(_company_facts(ctx).profitable_recession_year)


@metric("company_debenture_paid", Trigger.MONTH)
def company_debenture_paid(ctx: Context) -> Decimal:
    return _flag(_company_facts(ctx).paid_debenture_at_maturity)


# O vencimento encerra posição sem ordem do jogador: as medidas olham todo pregão
@metric("put_protection", Trigger.TICK)
def put_protection(ctx: Context) -> Decimal:
    return _flag(ctx.sources.derivative_facts(ctx.player_id).put_protected)


@metric("winning_ticket", Trigger.TICK)
def winning_ticket(ctx: Context) -> Decimal:
    return _flag(ctx.sources.derivative_facts(ctx.player_id).winning_ticket)


@metric("worthless_option", Trigger.TICK)
def worthless_option(ctx: Context) -> Decimal:
    return _flag(ctx.sources.derivative_facts(ctx.player_id).worthless_option)


@metric("covered_calls_expired", Trigger.TICK)
def covered_calls_expired(ctx: Context) -> Decimal:
    return Decimal(ctx.sources.derivative_facts(ctx.player_id).covered_calls_expired)


@metric("future_streak", Trigger.TICK)
def future_streak(ctx: Context) -> Decimal:
    return Decimal(ctx.sources.derivative_facts(ctx.player_id).future_streak)


@metric("founded_fund", Trigger.MONTH)
def founded_fund(ctx: Context) -> Decimal:
    if not ctx.settings.funds_enabled:
        return ZERO
    return _flag(
        repository.achievements.founded_funds(ctx.settings.id, ctx.player_id) > 0
    )


def _most_holders(ctx: Context) -> int:
    if not ctx.settings.funds_enabled:
        return 0
    return max(
        repository.achievements.fund_holder_counts(ctx.settings.id, ctx.player_id),
        default=0,
    )


@metric("fund_holders", Trigger.MONTH)
def fund_holders(ctx: Context) -> Decimal:
    """O maior número de cotistas, fora o gestor, de uma gestora que o jogador fundou ou gere."""
    return Decimal(_most_holders(ctx))


@metric("performance_fee_from_popular_fund", Trigger.MONTH)
def performance_fee_from_popular_fund(ctx: Context) -> Decimal:
    """Recebeu taxa de performance e a gestora tem pelo menos 3 cotistas."""
    if not ctx.settings.funds_enabled:
        return ZERO
    earned = repository.achievements.cashflow_total(
        ctx.settings.id, ctx.player_id, CashflowEventType.FUND_PERFORMANCE_FEE_INCOME
    )
    return _flag(earned > 0 and _most_holders(ctx) >= POPULAR_FUND_HOLDERS)


@metric("fund_net_assets", Trigger.MONTH)
def fund_net_assets(ctx: Context) -> Decimal:
    if not ctx.settings.funds_enabled:
        return ZERO
    return repository.achievements.fund_net_assets(ctx.settings.id, ctx.player_id)


@metric("offer_sold_out", Trigger.MONTH)
def offer_sold_out(ctx: Context) -> Decimal:
    if not ctx.settings.funds_enabled:
        return ZERO
    return _flag(
        repository.achievements.sold_out_offers(ctx.settings.id, ctx.player_id) > 0
    )


@metric("merger_approved", Trigger.MONTH)
def merger_approved(ctx: Context) -> Decimal:
    """Votou a favor de uma fusão de gestoras que a assembleia aprovou."""
    if not ctx.settings.funds_enabled:
        return ZERO
    return _flag(
        repository.achievements.approved_merger_votes(ctx.settings.id, ctx.player_id)
        > 0
    )


@metric("deposed_manager", Trigger.MONTH)
def deposed_manager(ctx: Context) -> Decimal:
    if not ctx.settings.funds_enabled:
        return ZERO
    return _flag(
        repository.achievements.deposed_as_manager(ctx.settings.id, ctx.player_id) > 0
    )


@metric("took_office", Trigger.MONTH)
def took_office(ctx: Context) -> Decimal:
    return _flag(ctx.government.took_office)


@metric("re_elected", Trigger.MONTH)
def re_elected(ctx: Context) -> Decimal:
    return _flag(ctx.government.re_elected)


@metric("founded_party", Trigger.MONTH)
def founded_party(ctx: Context) -> Decimal:
    return _flag(ctx.government.founded_party)


@metric("house_majority", Trigger.MONTH)
def house_majority(ctx: Context) -> Decimal:
    return _flag(ctx.government.house_majority)


@metric("promises_kept", Trigger.MONTH)
def promises_kept(ctx: Context) -> Decimal:
    return _flag(ctx.government.promises_kept)


@metric("survived_impeachment", Trigger.MONTH)
def survived_impeachment(ctx: Context) -> Decimal:
    return _flag(ctx.government.survived_impeachment)


@metric("was_impeached", Trigger.MONTH)
def was_impeached(ctx: Context) -> Decimal:
    return _flag(ctx.government.was_impeached)


@metric("beloved_term", Trigger.MONTH)
def beloved_term(ctx: Context) -> Decimal:
    return _flag(ctx.government.beloved_term)


@metric("leveraged_months_in_a_row", Trigger.MONTH)
def leveraged_months_in_a_row(ctx: Context) -> Decimal:
    """A maior sequência de meses fechados com operação alavancada aberta em todos os pregões, compra com margem ou venda a descoberto, e sem corte forçado."""
    cut_months = {
        (day.year, day.month)
        for day in repository.achievements.cashflow_dates(
            ctx.settings.id, ctx.player_id, FORCED_CUT_TYPES
        )
    }
    current = (ctx.today.year, ctx.today.month)
    leveraged: dict[tuple[int, int], bool] = {}
    for day in ctx.history:
        key = (day.snapshot_date.year, day.snapshot_date.month)
        is_leveraged = day.margin_loan > 0 or day.short_value < 0
        leveraged[key] = leveraged.get(key, True) and is_leveraged
    best = streak = 0
    previous: int | None = None
    for key in sorted(leveraged):
        if key >= current:
            break
        ordinal = key[0] * 12 + key[1]
        holds = leveraged[key] and key not in cut_months
        if holds and previous is not None and ordinal == previous + 1 and streak:
            streak += 1
        else:
            streak = 1 if holds else 0
        previous = ordinal
        best = max(best, streak)
    return Decimal(best)


@metric("overtime_months", Trigger.MONTH)
def overtime_months(ctx: Context) -> Decimal:
    """Os meses de 30 dias com a hora extra do CLT ligada; a recessão e a troca de profissão a desligam."""
    days = 0
    on_since: date | None = None
    for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id):
        switched = row.event_type is CashflowEventType.PROFESSION_SWITCHED
        ends = row.key in (
            ProfessionAction.OVERTIME_OFF.value,
            ProfessionAction.OVERTIME_ENDED.value,
        )
        if (switched or ends) and on_since is not None:
            days += (row.day - on_since).days
            on_since = None
        elif row.key == ProfessionAction.OVERTIME_ON.value and on_since is None:
            on_since = row.day
    if on_since is not None:
        days += (ctx.today - on_since).days
    return Decimal(days // OVERTIME_MONTH_DAYS)


@metric("payroll_bought_the_dip", Trigger.MONTH)
def payroll_bought_the_dip(ctx: Context) -> Decimal:
    """Tomou o consignado com o Ibovespa fundo, 30% ou mais abaixo do topo de 12 meses, e o quitou com a bolsa a menos de 5% do topo."""
    for loan in repository.achievements.payroll_loans(ctx.settings.id, ctx.player_id):
        if loan.paid_off_on is None:
            continue
        taken = stocks_drawdown(loan.contracted_on)
        paid = stocks_drawdown(loan.paid_off_on)
        if (
            taken is not None
            and paid is not None
            and taken >= TAKE_DRAWDOWN
            and paid < PAY_OFF_DRAWDOWN
        ):
            return ONE
    return ZERO


@metric("rented_properties", Trigger.MONTH)
def rented_properties(ctx: Context) -> Decimal:
    """Os imóveis do Locador que rendem aluguel hoje; o à venda rende até a venda concluir."""
    held = repository.real_estate.of_simulation(ctx.settings.id).get(ctx.player_id, [])
    renting = (PropertyStatus.RENTED, PropertyStatus.SELLING)
    return Decimal(sum(item.status in renting for item in held))


@metric("full_sale_payout", Trigger.ORDER)
def full_sale_payout(ctx: Context) -> Decimal:
    """O maior valor que uma venda de 100% da empresa do Empreendedor pagou; a venda sem a fração gravada não conta."""
    return max(
        (
            row.amount
            for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id)
            if row.key == ProfessionAction.SELL_CAPITAL.value and row.sold_share == ONE
        ),
        default=ZERO,
    )


@metric("max_price_months_in_a_row", Trigger.MONTH)
def max_price_months_in_a_row(ctx: Context) -> Decimal:
    """A maior sequência de meses fechados com o Autônomo cobrando o preço máximo durante o mês inteiro e sem nenhum mês sem clientes; a troca de profissão e a troca de preço sem o desvio gravado desfazem o preço máximo."""
    changes = [
        (
            row.day,
            row.price_deviation is not None and at_max_price(row.price_deviation),
        )
        for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id)
        if row.key == ProfessionAction.SET_PRICE.value
        or row.event_type is CashflowEventType.PROFESSION_SWITCHED
    ]
    if not changes:
        return ZERO
    no_clients = {
        (day.year, day.month)
        for day in repository.achievements.layoff_dates(ctx.settings.id, ctx.player_id)
    }
    current = (ctx.today.year, ctx.today.month)
    year, month = changes[0][0].year, changes[0][0].month
    at_max = False
    best = streak = 0
    pending = 0
    while (year, month) < current:
        first_day = date(year, month, 1)
        # O preço do 1º dia é o da última troca até ele
        while pending < len(changes) and changes[pending][0] <= first_day:
            at_max = changes[pending][1]
            pending += 1
        holds = at_max and (year, month) not in no_clients
        # Uma troca dentro do mês só mantém o mês se também for para o teto
        while pending < len(changes) and (
            changes[pending][0].year,
            changes[pending][0].month,
        ) == (year, month):
            at_max = changes[pending][1]
            holds = holds and at_max
            pending += 1
        streak = streak + 1 if holds else 0
        best = max(best, streak)
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return Decimal(best)


@metric("exchange_lock_saved", Trigger.MONTH)
def exchange_lock_saved(ctx: Context) -> Decimal:
    """Uma trava de câmbio do Exportador acabou com o dólar do dia 10% ou mais abaixo do dólar combinado; a trava sem os dólares gravados não conta."""
    for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id):
        if (
            row.key == ProfessionAction.EXCHANGE_LOCK_ENDED.value
            and row.locked_dollar is not None
            and row.spot_dollar is not None
            and row.spot_dollar <= row.locked_dollar * (1 - LOCK_SAVED_DROP)
        ):
            return ONE
    return ZERO


@metric("commission_capped_months", Trigger.MONTH)
def commission_capped_months(ctx: Context) -> Decimal:
    """Algum salário do Corretor chegou com a comissão no teto; vale a partir do primeiro mês em que isso acontece."""
    return _flag(
        repository.achievements.capped_commission_months(ctx.settings.id, ctx.player_id)
        > 0
    )


@metric("house_cdb_balance", Trigger.MONTH)
def house_cdb_balance(ctx: Context) -> Decimal:
    """O quanto o jogador tem aplicado nos CDBs da casa do Bancário."""
    return repository.achievements.fixed_income_balance_of_issuer(
        ctx.settings.id, ctx.player_id, house_cdb.ISSUER
    )


@metric("offer_commissions", Trigger.MONTH)
def offer_commissions(ctx: Context) -> Decimal:
    """As comissões de oferta de gestora que o jogador recebeu na partida."""
    if not ctx.settings.funds_enabled:
        return ZERO
    return repository.achievements.cashflow_total(
        ctx.settings.id, ctx.player_id, CashflowEventType.OFFER_COMMISSION
    )


@metric("debt_cut_term", Trigger.MONTH)
def debt_cut_term(ctx: Context) -> Decimal:
    return _flag(ctx.government.debt_cut_term)


@metric("surplus_term", Trigger.MONTH)
def surplus_term(ctx: Context) -> Decimal:
    return _flag(ctx.government.surplus_term)


@metric("state_company_doubled", Trigger.MONTH)
def state_company_doubled(ctx: Context) -> Decimal:
    """Uma estatal que o jogador fundou chegou a valer 2 vezes o que o governo investiu nela."""
    founded = ctx.government.founded_state_tickers
    if not founded:
        return ZERO
    for company in repository.state_company.of_simulation(ctx.settings.id):
        if company.ticker not in founded or company.invested <= 0:
            continue
        months = repository.state_company.months_of(company.id)
        if any(m.fair_value >= 2 * company.invested for m in months):
            return ONE
    return ZERO


@metric("aligned_commissioned_months", Trigger.MONTH)
def aligned_commissioned_months(ctx: Context) -> Decimal:
    return Decimal(ctx.government.aligned_commissioned_months)


# --------------------------------------------------
# MATCH_END: o resultado da partida
# --------------------------------------------------


@metric("matches_won", Trigger.MATCH_END)
def matches_won(ctx: Context) -> Decimal:
    return _flag(ctx.won_against_others)


@metric("won_expert_mode", Trigger.MATCH_END)
def won_expert_mode(ctx: Context) -> Decimal:
    return _flag(ctx.won_against_others and ctx.settings.expert_mode)


@metric("won_as_team", Trigger.MATCH_END)
def won_as_team(ctx: Context) -> Decimal:
    return _flag(
        ctx.won_against_others and ctx.settings.player_grouping is PlayerGrouping.TEAMS
    )


@metric("won_room_size", Trigger.MATCH_END)
def won_room_size(ctx: Context) -> Decimal:
    return Decimal(ctx.match.players_count) if ctx.won else ZERO


@metric("finished_to_end", Trigger.MATCH_END)
def finished_to_end(ctx: Context) -> Decimal:
    return _flag(not ctx.match.ended_by_goal)


@metric("won_goal_race", Trigger.MATCH_END)
def won_goal_race(ctx: Context) -> Decimal:
    return _flag(
        ctx.won
        and ctx.match.ended_by_goal
        and ctx.settings.game_type is GameType.GOAL_RACE
    )


@metric("won_financial_independence", Trigger.MATCH_END)
def won_financial_independence(ctx: Context) -> Decimal:
    return _flag(
        ctx.won
        and ctx.match.ended_by_goal
        and ctx.settings.game_type.has_independence_goal
    )


@metric("won_political_match", Trigger.MATCH_END)
def won_political_match(ctx: Context) -> Decimal:
    return _flag(ctx.won and ctx.settings.game_type is GameType.POLITICAL)


@metric("won_fund_takeover", Trigger.MATCH_END)
def won_fund_takeover(ctx: Context) -> Decimal:
    return _flag(ctx.won and ctx.settings.game_type is GameType.FUND_TAKEOVER)


@metric("won_without_buying", Trigger.MATCH_END)
def won_without_buying(ctx: Context) -> Decimal:
    """Venceu contra outros jogadores sem ter comprado uma ação, de qualquer classe."""
    return _flag(
        ctx.won_against_others
        and repository.achievements.equity_orders(
            ctx.settings.id, ctx.player_id, EquityEventType.BUY
        )
        == 0
    )


@metric("rock_bottom_comeback", Trigger.MATCH_END)
def rock_bottom_comeback(ctx: Context) -> Decimal:
    """A cota caiu 50% do pico e a partida termina com o patrimônio acima do capital inicial mais os aportes."""
    quotas = risk.quota_series([daily for _, daily in ctx.days])
    # A cota parte de 1: a queda desde o primeiro dia também conta
    peak = ONE
    deepest = ZERO
    for quota in quotas:
        peak = max(peak, quota)
        deepest = max(deepest, (peak - quota) / peak)
    provided = (
        ctx.sources.starting_cash(ctx.player_id) + ctx.snapshot.total_contribution
    )
    return _flag(
        deepest >= ROCK_BOTTOM_DEPTH and ctx.snapshot.total_networth > provided
    )


@metric("nepo_baby", Trigger.MATCH_END)
def nepo_baby(ctx: Context) -> Decimal:
    """Entrou na partida como Herdeiro e termina com menos patrimônio do que o capital com que abriu, a herança inclusa."""
    periods = repository.profession.periods(ctx.settings.id).get(ctx.player_id, [])
    started_as_heir = bool(periods) and periods[0].profession is Profession.HEIR
    return _flag(
        started_as_heir
        and ctx.snapshot.total_networth < ctx.sources.starting_cash(ctx.player_id)
    )


@metric("won_on_welfare", Trigger.MATCH_END)
def won_on_welfare(ctx: Context) -> Decimal:
    """Venceu a partida tendo sido Auxílio em todos os períodos de profissão."""
    periods = repository.profession.periods(ctx.settings.id).get(ctx.player_id, [])
    return _flag(
        ctx.won
        and bool(periods)
        and all(p.profession is Profession.WELFARE for p in periods)
    )


@metric("won_after_pension_conversion", Trigger.MATCH_END)
def won_after_pension_conversion(ctx: Context) -> Decimal:
    """Converteu a previdência do Aposentado em renda vitalícia e venceu a partida."""
    converted = any(
        row.key == ProfessionAction.CONVERT_PENSION.value
        for row in repository.achievements.life_log(ctx.settings.id, ctx.player_id)
    )
    return _flag(ctx.won and converted)
