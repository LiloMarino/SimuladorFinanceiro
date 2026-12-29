"""Apuração mensal do IR sobre o ganho líquido na venda de renda variável.

Segue o motor fiscal do Finance Manager, com as regras do Perguntas e Respostas
IRPF da Receita:
- o ganho líquido é o resultado do conjunto das operações do mês;
- o day trade pareia a 1ª compra com a 1ª venda do mesmo ativo no dia e paga 20%;
  a operação comum paga 15%; a venda a descoberto recomprada no mesmo dia é day trade;
- a venda a descoberto recomprada em outro dia entra no mês da recompra, com o
  resultado e o valor vendido daquela parte (que conta no teto de isenção);
- o ganho comum com ações é isento quando as vendas de ações do mês somam até
  R$ 20.000,00; a isenção cobre só ação em operação comum;
- o ganho com cripto é isento quando as vendas de cripto do mês somam até
  R$ 35.000,00; cripto paga 15% e não tem day trade distinto: toda venda é comum;
- o prejuízo comum (ação, ETF, BDR e cota de gestora) compensa ganho comum, o de day trade compensa
  day trade, o de FII compensa FII e o de cripto compensa cripto, no mês ou em
  qualquer mês seguinte;
- o FII paga 20%; a cota de gestora paga 15% e não tem isenção, como o ETF;
- o resultado de opção e de contrato futuro entra no conjunto comum ou no de day
  trade, sem isenção e sem contar no teto das vendas de ações;
- o DARF vence no último dia útil do mês seguinte; imposto abaixo de R$ 10,00 soma
  ao do período seguinte.
"""

from __future__ import annotations

import calendar
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.order_preview import TaxFreeCause, TaxPartDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import AssetClass, EquityEventType
from backend.core.money import CENT
from backend.core.utils import is_business_day
from backend.features.tax_policy import (
    LossPool,
    PolicyOn,
    SectorRule,
    TaxPolicy,
    default_policy_on,
)
from backend.features.variable_income.entities.position import Position

ZERO = Decimal(0)
# A casa mais fina de uma quantidade (cripto): o lucro por alíquota é arredondado nela
SHARE_PRECISION = Decimal("0.00000001")
DARF_MINIMUM = Decimal(10)


@dataclass(frozen=True, slots=True)
class ClosedResult:
    """Um resultado já apurado fora da renda variável à vista (opção ou contrato
    futuro), que vai direto ao conjunto comum ou ao de day trade do mês."""

    trade_date: date
    result: Decimal
    day_trade: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class DayTrade:
    ticker: str
    trade_date: date
    cost: Decimal
    proceeds: Decimal

    @property
    def result(self) -> Decimal:
        return self.proceeds - self.cost


@dataclass(frozen=True, slots=True, kw_only=True)
class PoolResult:
    taxable: Decimal
    # A base por alíquota: o `tax` é a soma de alíquota vezes base, nunca abaixo de zero
    bases: Mapping[Decimal, Decimal]
    tax: Decimal
    loss_after: Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class MonthlyTax:
    """A apuração de um mês. `tax` é o imposto do próprio mês, em centavos; o
    `darf_amount` soma a ele o que vinha carregado abaixo do mínimo, e só existe
    quando o total chega ao mínimo do DARF."""

    year: int
    month: int
    stock_sales: Decimal
    crypto_sales: Decimal
    exempt_profit: Decimal
    # A parte do `exempt_profit` que vem de ações em operação comum
    stock_exempt_profit: Decimal
    pools: Mapping[LossPool, PoolResult]
    tax: Decimal
    darf_amount: Decimal | None
    due_date: date | None


@dataclass(slots=True)
class _Category:
    result: Decimal = ZERO
    sales: Decimal = ZERO
    # Parte do resultado que vem de setor taxado, por pontos somados à alíquota
    taxed: defaultdict[Decimal, Decimal] = field(
        default_factory=lambda: defaultdict(Decimal)
    )


def _consume(
    legs: Sequence[tuple[int, EquityEventDTO]],
    quantity: Decimal,
    matched: dict[int, Decimal],
) -> Decimal:
    """Consome `quantity` das pernas pela ordem e devolve o valor financeiro delas."""
    value = ZERO
    for index, leg in legs:
        if quantity == 0:
            break
        taken = min(leg.quantity, quantity)
        matched[index] = taken
        value += taken * leg.price
        quantity -= taken
    return value


def settle_day_trades(
    events: Sequence[EquityEventDTO],
    without_day_trade: AbstractSet[str] = frozenset(),
) -> tuple[list[EquityEventDTO], list[DayTrade]]:
    """Separa o day trade do resto: devolve os eventos com a parte pareada
    descontada, na ordem recebida (cronológica), e os day trades de cada (ativo, dia).
    Os ativos de `without_day_trade` não pareiam: toda venda deles é operação comum."""
    by_day: defaultdict[tuple[str, date], list[tuple[int, EquityEventDTO]]]
    by_day = defaultdict(list)
    for index, event in enumerate(events):
        by_day[(event.ticker, event.event_date)].append((index, event))

    matched: dict[int, Decimal] = {}
    day_trades: list[DayTrade] = []
    for (ticker, trade_date), legs in by_day.items():
        if ticker in without_day_trade:
            continue
        buys = [leg for leg in legs if leg[1].event_type is EquityEventType.BUY]
        sells = [leg for leg in legs if leg[1].event_type is EquityEventType.SELL]
        quantity = min(
            sum((event.quantity for _, event in buys), ZERO),
            sum((event.quantity for _, event in sells), ZERO),
        )
        if quantity == 0:
            continue
        day_trades.append(
            DayTrade(
                ticker=ticker,
                trade_date=trade_date,
                cost=_consume(buys, quantity, matched),
                proceeds=_consume(sells, quantity, matched),
            )
        )

    settled = [
        event.model_copy(update={"quantity": event.quantity - matched.get(index, ZERO)})
        for index, event in enumerate(events)
        if matched.get(index, ZERO) != event.quantity
    ]
    return settled, day_trades


def _sales_results(
    settled: Iterable[EquityEventDTO],
    positions: dict[str, Position],
) -> Iterator[tuple[EquityEventDTO, Decimal, Decimal]]:
    """Cada realização assentada com o resultado dela e o volume de venda que ela
    leva ao mês, sobre o preço médio fiscal que só as sobras do day trade movem.
    `positions` é o preço médio fiscal de partida e termina no de chegada.

    A venda de posição comprada realiza no dia da venda, com o valor vendido como
    volume. A venda a descoberto realiza na recompra, no dia
    dela, com o preço médio da venda menos o preço pago como resultado e o valor
    vendido daquela parte como volume."""
    for event in settled:
        position = positions.setdefault(event.ticker, Position(event.ticker))
        match event.event_type:
            case EquityEventType.BUY:
                covered = min(event.quantity, max(-position.size, ZERO))
                sold_value = position.avg_price * covered
                gain = position.apply_buy(event.price, event.quantity)
                if covered > 0:
                    yield event, gain, sold_value
            case EquityEventType.TRANSFER_IN | EquityEventType.MERGE_IN:
                position.update_buy(event.price, event.quantity)
            case EquityEventType.SPLIT:
                position.update_split(event.quantity)
            case EquityEventType.SELL:
                owned = min(event.quantity, max(position.size, ZERO))
                gain = position.apply_sell(event.price, event.quantity)
                if owned > 0:
                    yield event, gain, event.price * owned
            case EquityEventType.FRACTION_SELL:
                yield (
                    event,
                    (event.price - position.avg_price) * event.quantity,
                    event.price * event.quantity,
                )
                position.update_sell(event.quantity)
            case EquityEventType.TRANSFER_OUT | EquityEventType.MERGE_OUT:
                # A integralização e a fusão levam o custo junto: não geram resultado
                position.update_sell(event.quantity)


def _pool(asset_class: AssetClass, day_trade: bool) -> LossPool:
    if asset_class is AssetClass.FII:
        return LossPool.FII
    if asset_class is AssetClass.CRYPTO:
        return LossPool.CRYPTO
    if day_trade:
        return LossPool.DAY_TRADE
    return LossPool.COMMON


def _months(first: tuple[int, int], last: date) -> Iterator[tuple[int, int]]:
    year, month = first
    while (year, month) <= (last.year, last.month):
        yield year, month
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)


def darf_due_date(year: int, month: int) -> date:
    """Último dia útil do mês seguinte ao da apuração, no calendário do tick."""
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
    day = date(next_year, next_month, calendar.monthrange(next_year, next_month)[1])
    while not is_business_day(day):
        day -= timedelta(days=1)
    return day


def sector_rule_of(
    ticker: str,
    policy: TaxPolicy,
    classification: Mapping[str, StockSegmentDTO] | None,
) -> SectorRule | None:
    """A regra de setor que vale para o ativo na política dada."""
    located = (classification or {}).get(ticker)
    return policy.sector_rule(
        located.sector if located else None, located.segment if located else None
    )


def _bases_by_rate(
    members: Sequence[_Category], taxable: Decimal, net: Decimal, base: Decimal
) -> dict[Decimal, Decimal]:
    """A base do conjunto por alíquota. O ganho de setor com alíquota própria sai da geral
    `base` na mesma fração em que a compensação de prejuízo reduziu a base do conjunto, e o
    desconto leva o setor a 0%, nunca a menos."""
    if taxable <= ZERO:
        return {}
    by_extra: defaultdict[Decimal, Decimal] = defaultdict(Decimal)
    for item in members:
        for extra, result in item.taxed.items():
            by_extra[extra] += result
    bases: defaultdict[Decimal, Decimal] = defaultdict(Decimal, {base: taxable})
    for extra, gain in by_extra.items():
        moved = max(gain, ZERO) * taxable / net
        bases[base] -= moved
        bases[base + max(extra, -base)] += moved
    return dict(bases)


@dataclass(frozen=True, slots=True, kw_only=True)
class SaleTax:
    """O que uma venda muda no imposto do mês: a apuração com ela menos a apuração sem ela."""

    tax: Decimal
    parts: list[TaxPartDTO]
    free_cause: TaxFreeCause | None


def sale_tax(
    without: MonthlyTax | None,
    with_sale: MonthlyTax,
    *,
    profit: Decimal,
    exempt_sector: bool,
) -> SaleTax:
    """O imposto que a venda acrescenta ao mês e o lucro que ela põe na conta, por alíquota.

    As partes somam o imposto: a alíquota vezes o lucro de cada uma, em centavos, é o `tax`. Sem
    imposto a mais, ou sem divisão em lucros positivos, a lista vem vazia."""
    before = without.pools.values() if without else ()
    after = with_sale.pools.values()
    # A diferença é arredondada uma vez só, para as partes fecharem com ela
    tax = (
        sum((p.tax for p in after), ZERO) - sum((p.tax for p in before), ZERO)
    ).quantize(CENT, ROUND_HALF_UP)

    moved: defaultdict[Decimal, Decimal] = defaultdict(Decimal)
    for pool in after:
        for rate, base in pool.bases.items():
            moved[rate] += base
    for pool in before:
        for rate, base in pool.bases.items():
            moved[rate] -= base
    # A base que passa a 0% não paga; o resíduo da divisão da compensação sai no arredondamento
    parts = [
        TaxPartDTO(rate=rate, profit=amount)
        for rate, base in sorted(moved.items(), reverse=True)
        if rate and (amount := base.quantize(SHARE_PRECISION, ROUND_HALF_UP))
    ]
    total = sum((part.rate * part.profit for part in parts), ZERO)
    if (
        tax <= ZERO
        or any(part.profit < ZERO for part in parts)
        or total.quantize(CENT, ROUND_HALF_UP) != tax
    ):
        parts = []

    free_cause: TaxFreeCause | None = None
    if tax == ZERO:
        if profit <= ZERO:
            free_cause = "no_profit"
        elif exempt_sector:
            free_cause = "exempt_sector"
        elif with_sale.exempt_profit > (without.exempt_profit if without else ZERO):
            free_cause = "exempt_sales"
        elif without and any(
            with_sale.pools[pool].loss_after < without.pools[pool].loss_after
            for pool in LossPool
        ):
            free_cause = "loss"
        # Lucro sobre o preço médio com prejuízo no day trade: o imposto casa a venda com a compra de hoje
        elif with_sale.pools[LossPool.DAY_TRADE].loss_after > (
            without.pools[LossPool.DAY_TRADE].loss_after if without else ZERO
        ):
            free_cause = "day_trade_loss"
    return SaleTax(tax=tax, parts=parts, free_cause=free_cause)


@dataclass(frozen=True, slots=True)
class TaxLedger:
    """Os meses fechados de uma carteira e o que o mês seguinte herda deles: o preço
    médio fiscal, o prejuízo de cada conjunto de compensação e o saldo abaixo do mínimo
    do DARF. A regra de um mês fechado não muda, então a apuração segue dele em diante."""

    next_month: tuple[int, int]
    months: tuple[MonthlyTax, ...]
    positions: Mapping[str, Position]
    losses: Mapping[LossPool, Decimal]
    carried: Decimal


def assess(
    events: Sequence[EquityEventDTO],
    asset_classes: Mapping[str, AssetClass],
    today: date,
    policy_on: PolicyOn = default_policy_on,
    classification: Mapping[str, StockSegmentDTO] | None = None,
    opening: TaxLedger | None = None,
    closed: Sequence[ClosedResult] = (),
) -> list[MonthlyTax]:
    """Todos os meses da primeira operação até o mês de `today`, com o prejuízo e o
    saldo abaixo do mínimo atravessando de um mês para o outro. `events` vem em
    ordem cronológica, como `get_equity_events` devolve.

    Com `opening`, `events` são os do mês em aberto em diante e o resultado traz os
    meses fechados do `opening` antes dos apurados aqui.

    As alíquotas e o teto de isenção de cada mês são os vigentes no último dia dele (ou
    em `today`, no mês corrente); a regra de setor vale pelo dia de cada venda."""
    months, _ = _run(
        events, asset_classes, today, policy_on, classification, opening, closed
    )
    return [*opening.months, *months] if opening else months


def close_months(
    events: Sequence[EquityEventDTO],
    asset_classes: Mapping[str, AssetClass],
    today: date,
    policy_on: PolicyOn = default_policy_on,
    classification: Mapping[str, StockSegmentDTO] | None = None,
    opening: TaxLedger | None = None,
    closed: Sequence[ClosedResult] = (),
) -> TaxLedger | None:
    """Fecha todos os meses anteriores ao de `today`. `events` são os dos meses a
    fechar, ou deles em diante (os do mês corrente não entram na conta). Sem nenhum
    mês a fechar devolve `opening`."""
    last_closed = date(today.year, today.month, 1) - timedelta(days=1)
    closing = [event for event in events if event.event_date <= last_closed]
    settled_before = [c for c in closed if c.trade_date <= last_closed]
    if opening is None and not closing and not settled_before:
        return None
    if opening and opening.next_month > (last_closed.year, last_closed.month):
        return opening
    months, state = _run(
        closing,
        asset_classes,
        last_closed,
        policy_on,
        classification,
        opening,
        settled_before,
    )
    positions, losses, carried = state
    return TaxLedger(
        next_month=(today.year, today.month),
        months=(*opening.months, *months) if opening else tuple(months),
        positions=positions,
        losses=losses,
        carried=carried,
    )


def _run(
    events: Sequence[EquityEventDTO],
    asset_classes: Mapping[str, AssetClass],
    today: date,
    policy_on: PolicyOn,
    classification: Mapping[str, StockSegmentDTO] | None,
    opening: TaxLedger | None,
    closed: Sequence[ClosedResult],
) -> tuple[
    list[MonthlyTax], tuple[dict[str, Position], dict[LossPool, Decimal], Decimal]
]:
    """Apura os meses do primeiro (o seguinte ao `opening`, ou o da primeira operação)
    ao de `today` e devolve também o estado que o mês depois do último herda."""
    positions = {t: replace(p) for t, p in opening.positions.items()} if opening else {}
    losses: dict[LossPool, Decimal] = (
        dict(opening.losses) if opening else dict.fromkeys(LossPool, ZERO)
    )
    carried = opening.carried if opening else ZERO
    if opening is None and not events and not closed:
        return [], (positions, losses, carried)
    if opening:
        first = opening.next_month
    else:
        start = min(
            [event.event_date for event in events[:1]]
            + [item.trade_date for item in closed]
        )
        first = (start.year, start.month)
    # Resultado de cada (mês, classe, day trade ou não)
    by_month: defaultdict[tuple[int, int], dict[tuple[AssetClass, bool], _Category]]
    by_month = defaultdict(dict)

    def category(day: date, ticker: str, day_trade: bool) -> _Category:
        key = (asset_classes[ticker].tax_class, day_trade)
        return by_month[(day.year, day.month)].setdefault(key, _Category())

    def add(
        item: _Category, ticker: str, day: date, result: Decimal, sales: Decimal
    ) -> None:
        # A venda de setor isento conta no volume do mês e sai do ganho e do prejuízo
        item.sales += sales
        rule = sector_rule_of(ticker, policy_on(day), classification)
        if rule is not None and rule.exempt:
            return
        item.result += result
        if rule is not None and rule.extra:
            item.taxed[rule.extra] += result

    without_day_trade = {t for t, cls in asset_classes.items() if cls.fractional}
    settled, day_trades = settle_day_trades(events, without_day_trade)
    for sale, result, volume in _sales_results(settled, positions):
        item = category(sale.event_date, sale.ticker, day_trade=False)
        add(item, sale.ticker, sale.event_date, result, volume)
    for trade in day_trades:
        item = category(trade.trade_date, trade.ticker, day_trade=True)
        add(item, trade.ticker, trade.trade_date, trade.result, trade.proceeds)

    outside: defaultdict[tuple[tuple[int, int], LossPool], Decimal]
    outside = defaultdict(Decimal)
    for item in closed:
        month_of = (item.trade_date.year, item.trade_date.month)
        pool = LossPool.DAY_TRADE if item.day_trade else LossPool.COMMON
        outside[(month_of, pool)] += item.result

    months: list[MonthlyTax] = []

    for year, month in _months(first, today):
        raw = by_month.get((year, month), {})
        month_end = date(year, month, calendar.monthrange(year, month)[1])
        policy = policy_on(min(month_end, today))
        limits = policy.exemption_limits
        class_sales = {
            cls: sum(
                (item.sales for (c, _), item in raw.items() if c is cls),
                ZERO,
            )
            for cls in limits
        }

        # O ganho comum de cada classe com isenção sai da base quando as vendas
        # do mês dela ficam dentro do teto
        exempt_keys = {
            (cls, False)
            for cls, limit in limits.items()
            if (item := raw.get((cls, False))) is not None
            and item.result > ZERO
            and class_sales[cls] <= limit
        }
        exempt_profit = sum((raw[key].result for key in exempt_keys), ZERO)
        stock_exempt_profit = (
            raw[(AssetClass.STOCK, False)].result
            if (AssetClass.STOCK, False) in exempt_keys
            else ZERO
        )

        # Líquido de cada conjunto de compensação, abatido do prejuízo acumulado
        pools: dict[LossPool, PoolResult] = {}
        for pool in LossPool:
            members = [
                item
                for (cls, day_trade), item in raw.items()
                if _pool(cls, day_trade) is pool and (cls, day_trade) not in exempt_keys
            ]
            net = sum((item.result for item in members), ZERO)
            net += outside.get(((year, month), pool), ZERO)
            if net > ZERO:
                compensated = min(losses[pool], net)
                taxable = net - compensated
                losses[pool] -= compensated
            else:
                taxable = ZERO
                losses[pool] -= net
            # O imposto do conjunto nunca é negativo: o desconto de setor abate só o que a alíquota cobraria
            bases = _bases_by_rate(members, taxable, net, policy.rates[pool])
            pools[pool] = PoolResult(
                taxable=taxable,
                bases=bases,
                tax=max(ZERO, sum((r * b for r, b in bases.items()), ZERO)),
                loss_after=losses[pool],
            )

        tax = sum((p.tax for p in pools.values()), ZERO).quantize(CENT, ROUND_HALF_UP)
        due = carried + tax
        emits = due >= DARF_MINIMUM
        months.append(
            MonthlyTax(
                year=year,
                month=month,
                stock_sales=class_sales[AssetClass.STOCK],
                crypto_sales=class_sales[AssetClass.CRYPTO],
                exempt_profit=exempt_profit,
                stock_exempt_profit=stock_exempt_profit,
                pools=pools,
                tax=tax,
                darf_amount=due if emits else None,
                due_date=darf_due_date(year, month) if emits else None,
            )
        )
        carried = ZERO if emits else due

    return months, (positions, losses, carried)
