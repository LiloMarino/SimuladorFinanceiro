"""
Medição do ciclo de emissões de uma gestora, sem limite e com o dinheiro dos investidores em
2 ou 3 reais por real aportado.

Roda o FundBook, o InvestorPool, o livro de ofertas e o formador de mercado de verdade, com o
repositório em memória dos testes, sem banco e sem servidor. É determinístico: rendimento
constante e preço sem desvio aleatório.

Sala: 4 participantes com R$ 10 mil e R$ 500 por mês. O fundador integraliza R$ 5 mil, os outros
três compram a oferta pública e não operam mais. Três roteiros do fundador:

    receita no livro   aplica em renda fixa e, nos 20 pregões antes de cada emissão, compra cota
                       no livro até 19,5% de ágio com o próprio caixa, revendendo ao formador
    receita, ágio dado aplica em renda fixa e emite com o ágio de 19,5% garantido de graça
                       (o pior caso: a sala inteira colabora para segurar o preço)
    gestora honesta    rende CDI + 6% ao ano, não compra a própria cota e emite uma vez por ano

    uv run python -m scripts.fund_issuance_cycle
    uv run python -m scripts.fund_issuance_cycle --years 2 --out logs/curto.txt
"""

import argparse
from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_FLOOR, Decimal
from enum import StrEnum
from pathlib import Path
from unittest.mock import patch

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import OrderAction
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import next_business_day
from backend.features.funds import fund_book as fund_book_module
from backend.features.funds.fund_book import Fund
from backend.features.market_maker.deviation import no_noise
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.features.ventures import investor_pool as investor_pool_module
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.issuance import ISSUANCE_LIMIT
from backend.features.ventures.venture import BOOK_PRICE_SESSIONS
from tests.fakes import client
from tests.test_fund_book import (
    FundEngine,
    MemoryComanagers,
    MemoryDirectedIssuances,
    MemoryFunds,
)

TICKER = "AURA11"
START = date(2020, 1, 6)
SESSIONS_PER_YEAR = 252
STARTING_CASH = Decimal(10000)
MONTHLY = Decimal(500)
FOUNDING = Decimal(5000)
OFFER = Decimal(300)
DAILY_CDI = Decimal("0.0004")
# A SELIC ao ano que divide o dinheiro dos dois públicos: o CDI do roteiro, composto
ANNUAL_CDI = (1 + DAILY_CDI) ** 252 - 1
# Quanto a gestora honesta rende acima do CDI, ao ano
HONEST_EXCESS = 0.06
# PIB de 2% mais IPCA de 5% ao ano
ECONOMY = Decimal("0.07")
# O ágio que a receita persegue: perto dos 20% em que o formador compra a sobra inteira
TARGET_PREMIUM = Decimal("0.195")
CENT = Decimal("0.000001")

PLAYERS = [
    PlayerDTO(id=i, user_id=i, client_id=client(name), nickname=name)
    for i, name in enumerate(("Gestor", "Ana", "Bia", "Caio"), start=1)
]
FOUNDER, *GUESTS = PLAYERS


class Script(StrEnum):
    BOOK = "receita no livro"
    FREE_PREMIUM = "receita, ágio dado"
    HONEST = "gestora honesta"


POOLS: dict[str, Decimal | None] = {
    "sem bolso": None,
    "bolso 2x": Decimal(2),
    "bolso 3x": Decimal(3),
}


@dataclass
class Result:
    net_assets: Decimal
    maker_paid: Decimal
    fees: Decimal
    founder_net_worth: Decimal
    exit_cash: Decimal
    exit_quotas: Decimal
    exit_sessions: int
    # O valor ofertado e o vendido de cada emissão, na ordem
    issuances: list[tuple[Decimal, Decimal]]
    pool_total: Decimal | None
    pool_free: Decimal | None


@contextmanager
def _in_memory(memory: MemoryFunds) -> Generator[None]:
    """Troca o banco e os singletons do jogo por versões em memória durante uma rodada."""

    class Silent:
        def subscribed_clients(self, event: object) -> set:
            return set()

        def requests(self, event: object) -> dict:
            return {}

        def remember_request(self, *_: object) -> None:
            pass

        def notify(self, *_: object, **__: object) -> None:
            pass

    with (
        patch.object(repository, "fund", memory),
        patch.object(repository, "venture", memory),
        patch.object(repository, "fund_comanager", MemoryComanagers()),
        patch.object(repository, "fund_directed_issuance", MemoryDirectedIssuances()),
        patch.object(repository.player, "founding_ban_lifted_on", lambda *_: None),
        patch.object(repository.portfolio, "get_equity_events", lambda *_: []),
        patch.object(SimulationManager, "_fund_players", {}),
        patch.object(EventManager, "push_event", lambda _: None),
        patch.object(UserManager, "get_user", lambda _: None),
        patch.object(UserManager, "get_player", lambda _: None),
        patch.object(UserManager, "get_user_id", lambda _: FOUNDER.id),
        patch.object(UserManager, "get_player_id", lambda _: FOUNDER.id),
        patch.object(RealtimeBrokerManager, "get_broker", lambda: Silent()),
        patch.object(fund_book_module, "index_daily_rate", lambda *_: DAILY_CDI),
        patch.object(fund_book_module, "annual_index_rate", lambda *_: ANNUAL_CDI),
    ):
        yield


class Match:
    """Uma partida só com a gestora: o dia segue a ordem do tick do jogo."""

    def __init__(self, memory: MemoryFunds, script: Script, pooled: bool) -> None:
        self.script = script
        self.memory = memory
        self.engine = FundEngine()
        self.engine.current_date = START
        self.invested = {player.id: STARTING_CASH for player in PLAYERS}
        for player in PLAYERS:
            self.engine.cash[player.client_id] = STARTING_CASH
        self.pool = (
            InvestorPool(
                1,
                lambda: self.invested,
                lambda _: ECONOMY,
                lambda: fund_book_module.selic_income_share(self.engine.current_date),
            )
            if pooled
            else None
        )
        self.book = fund_book_module.FundBook(
            1,
            self.engine,
            lambda player_id: PLAYERS[player_id - 1].client_id,
            participants=lambda: PLAYERS,
            noise=no_noise,
            investor_pool=self.pool,
        )
        self.fees = Decimal(0)
        self.maker_paid = Decimal(0)
        self.engine.receive_fund_fee = self._receive_fee
        excess = HONEST_EXCESS if script is Script.HONEST else 0.0
        daily = (1 + float(DAILY_CDI)) * (1 + excess) ** (1 / SESSIONS_PER_YEAR)
        self.daily_growth = Decimal(str(round(daily, 10)))
        self.sessions = 0
        # Pregões desde que a última venda de cotas novas fechou
        self.idle = 0
        self._found()

    def _receive_fee(self, client_id, amount: Decimal, performance: bool) -> None:
        self.fees += amount
        self.engine.cash[client_id] += amount

    def _found(self) -> None:
        self.book.found(
            ticker=TICKER,
            name="Aura",
            founder_player_id=FOUNDER.id,
            manager_player_id=FOUNDER.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        self.fund: Fund = self.book.get(TICKER)
        subscribe_maker = self.fund.account.subscribe_maker

        def counted(size: Decimal, price: Decimal) -> None:
            self.maker_paid += size * price
            subscribe_maker(size, price)

        self.fund.account.subscribe_maker = counted
        self.book.contribute(TICKER, FOUNDER.client_id, FOUNDING, {})
        self.book.open_offer(TICKER, OFFER)
        for guest in GUESTS:
            price = self.fund.nav or Decimal(100)
            quotas = (self.engine.cash[guest.client_id] / price).to_integral_value(
                rounding=ROUND_FLOOR
            )
            self._market(guest, OrderAction.BUY, min(quotas, OFFER / len(GUESTS)))

    def _market(self, player: PlayerDTO, action: OrderAction, size: Decimal) -> None:
        if size > 0:
            self.engine.matching_engine.submit(
                MarketOrder(
                    client_id=player.client_id,
                    ticker=TICKER,
                    size=size,
                    action=action,
                    placed_on=self.engine.current_date,
                )
            )

    def _limit(self, action: OrderAction, size: Decimal, price: float) -> None:
        self.engine.matching_engine.submit(
            LimitOrder(
                client_id=FOUNDER.client_id,
                ticker=TICKER,
                size=size,
                action=action,
                placed_on=self.engine.current_date,
                price=price,
            )
        )

    def _quotas_of(self, player: PlayerDTO) -> Decimal:
        position = self.engine.broker.get_positions(player.client_id).get(TICKER)
        return position.size if position else Decimal(0)

    def _book_orders(self, action: OrderAction) -> list[LimitOrder]:
        """As ordens de um lado do livro da cota, da mais barata à mais cara."""
        return sorted(
            (
                order
                for order in self.engine.matching_engine.order_book.get_orders(TICKER)
                if isinstance(order, LimitOrder) and order.action == action
            ),
            key=lambda order: order.price,
        )

    def sell_to_maker(self, size: Decimal) -> None:
        """Vende até `size` cotas do fundador nas compras que o livro tem agora."""
        bids = reversed(self._book_orders(OrderAction.BUY))
        filled, floor_price = Decimal(0), None
        for order in bids:
            if filled >= size:
                break
            filled += order.remaining
            floor_price = order.price
        if floor_price is not None:
            self._limit(OrderAction.SELL, min(size, filled), floor_price)

    def push_premium(self) -> None:
        """Revende o que o fundador comprou para o ágio e compra de novo, até o ágio alvo."""
        extra = self._quotas_of(FOUNDER) - FOUNDING / 100
        if extra > 0:
            self.sell_to_maker(extra)
        nav = self.fund.nav
        if nav is None:
            return
        cap = float(round(nav * (1 + TARGET_PREMIUM), 2))
        cash = self.engine.cash[FOUNDER.client_id]
        asks = [o for o in self._book_orders(OrderAction.SELL) if o.price <= cap]
        size, price = Decimal(0), None
        for order in asks:
            # A ordem limite reserva o caixa pelo preço dela: a quantidade cabe nele
            room = (cash / Decimal(str(order.price))).to_integral_value(
                rounding=ROUND_FLOOR
            ) - size
            take = min(order.remaining, room)
            if take <= 0:
                break
            size += take
            price = order.price
        if price is not None:
            self._limit(OrderAction.BUY, size, price)

    def _issue(self) -> None:
        size = (self.fund.account.quotas * ISSUANCE_LIMIT).to_integral_value(
            rounding=ROUND_FLOOR
        )
        if self.script is Script.FREE_PREMIUM and self.fund.nav is not None:
            price = float(self.fund.nav * (1 + TARGET_PREMIUM))
            self.fund.closes = [price] * BOOK_PRICE_SESSIONS
        self.book.announce_issuance(TICKER, size)

    def _act(self) -> None:
        """A vez do fundador no pregão."""
        fund = self.fund
        busy = fund.issuance is not None or fund.account.offer_remaining is not None
        if busy:
            self.idle = 0
            if self.script is Script.BOOK:
                self.sell_to_maker(self._quotas_of(FOUNDER) - FOUNDING / 100)
            return
        self.idle += 1
        if self.script is Script.HONEST:
            # Uma emissão por ano, a primeira com a janela de desempenho cheia
            if self.sessions % SESSIONS_PER_YEAR == SESSIONS_PER_YEAR // 2:
                self._issue()
        elif self.idle > BOOK_PRICE_SESSIONS:
            self._issue()
        elif self.script is Script.BOOK:
            self.push_premium()

    def _grow(self) -> None:
        """A carteira da gestora rende o dia sobre o caixa dela."""
        account = self.fund.account.client_id
        self.engine.cash[account] = (
            self.engine.cash[account] * self.daily_growth
        ).quantize(CENT)

    def session(self, day: date, act: Callable[[], None]) -> None:
        month_turned = day.month != self.engine.current_date.month
        self.engine.current_date = day
        self.sessions += 1
        self._grow()
        self.book.on_open(day)
        act()
        if month_turned:
            for player in PLAYERS:
                self.engine.cash[player.client_id] += MONTHLY
                self.invested[player.id] += MONTHLY
            self.book.on_month(day)
        self.book.on_close(day)

    def run(self, years: int) -> Result:
        day = START
        for _ in range(years * SESSIONS_PER_YEAR):
            day = next_business_day(day)
            self.session(day, self._act)
        fund = self.fund
        net_assets = (fund.nav or Decimal(0)) * fund.account.quotas
        founder = self.engine.cash[FOUNDER.client_id] + self._quotas_of(FOUNDER) * (
            fund.nav or Decimal(0)
        )
        maker_paid, fees = self.maker_paid, self.fees
        pool = self.pool
        pool_total, pool_free = (
            (pool.total, pool.free(fund.terms.risk_type)) if pool else (None, None)
        )
        issuances = [
            (i.quotas * i.price, i.sold * i.price)
            for i in self.memory.issuances_saved.get(fund.terms.id, [])
        ]

        # A saída: o fundador vende as cotas dele aos poucos, o que o livro aceita por pregão
        quotas, before, sessions = self._quotas_of(FOUNDER), Decimal(0), 0
        proceeds = Decimal(0)

        def leave() -> None:
            nonlocal proceeds
            cash = self.engine.cash[FOUNDER.client_id]
            self.sell_to_maker(self._quotas_of(FOUNDER))
            proceeds += self.engine.cash[FOUNDER.client_id] - cash

        while self._quotas_of(FOUNDER) > 0 and sessions < SESSIONS_PER_YEAR:
            day = next_business_day(day)
            before = self._quotas_of(FOUNDER)
            self.session(day, leave)
            sessions += 1
            if self._quotas_of(FOUNDER) == before:
                break
        return Result(
            net_assets=net_assets,
            maker_paid=maker_paid,
            fees=fees,
            founder_net_worth=founder,
            exit_cash=proceeds,
            exit_quotas=quotas - self._quotas_of(FOUNDER),
            exit_sessions=sessions,
            issuances=issuances,
            pool_total=pool_total,
            pool_free=pool_free,
        )


def simulate(script: Script, per_contributed: Decimal | None, years: int) -> Result:
    memory = MemoryFunds()
    with (
        _in_memory(memory),
        patch.object(
            investor_pool_module,
            "POOL_PER_CONTRIBUTED",
            per_contributed or Decimal(0),
        ),
    ):
        return Match(memory, script, per_contributed is not None).run(years)


def money(value: Decimal | None) -> str:
    if value is None:
        return "-"
    number = float(value)
    for size, unit in ((1e12, "tri"), (1e9, "bi"), (1e6, "mi"), (1e3, "mil")):
        if abs(number) >= size:
            return f"R$ {number / size:.1f} {unit}".replace(".", ",")
    return f"R$ {number:.0f}"


def _sold(result: Result) -> str:
    return f"{sum(1 for _, sold in result.issuances if sold > 0)} de {len(result.issuances)}"


ROWS = (
    ("PL final da gestora", lambda r: money(r.net_assets)),
    ("Pago pelo formador em cotas novas", lambda r: money(r.maker_paid)),
    (
        "Parte do PL que veio do formador",
        lambda r: f"{float(r.maker_paid / r.net_assets):.0%}" if r.net_assets else "-",
    ),
    ("Taxas recebidas pelo fundador", lambda r: money(r.fees)),
    ("Patrimônio final do fundador", lambda r: money(r.founder_net_worth)),
    (
        "Saída pelo livro (cotas e valor)",
        lambda r: f"{r.exit_quotas:.0f} por {money(r.exit_cash)}",
    ),
    ("Pregões para sair", lambda r: str(r.exit_sessions)),
    ("Emissões que venderam", _sold),
    ("Bolso ao fim (total)", lambda r: money(r.pool_total)),
    ("Bolso ao fim (livre)", lambda r: money(r.pool_free)),
)


def table(results: dict[str, Result]) -> list[str]:
    lines = [f"{'':36}" + "".join(f"{name:>22}" for name in results)]
    for label, value in ROWS:
        lines.append(
            f"{label:36}" + "".join(f"{value(r):>22}" for r in results.values())
        )
    return lines


def issuance_table(results: dict[str, Result]) -> list[str]:
    """Vendido e ofertado de cada uma das primeiras emissões."""
    lines = [
        f"{'Emissão (vendido / ofertado)':36}" + "".join(f"{n:>30}" for n in results)
    ]
    longest = max(len(r.issuances) for r in results.values())
    shown = sorted({*range(min(longest, 8)), *range(max(longest - 3, 0), longest)})
    for index in shown:
        cells = []
        for result in results.values():
            if index < len(result.issuances):
                offered, sold = result.issuances[index]
                cells.append(f"{money(sold)} / {money(offered)}")
            else:
                cells.append("-")
        lines.append(f"{index + 1:<36}" + "".join(f"{c:>30}" for c in cells))
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", type=int, default=6)
    parser.add_argument(
        "--out", type=Path, default=Path("logs/fund_issuance_cycle.txt")
    )
    args = parser.parse_args()

    months = args.years * 12
    invested = len(PLAYERS) * (STARTING_CASH + MONTHLY * months)
    lines = [
        f"Ciclo de emissões em {args.years} anos; a sala aporta {money(invested)} "
        "(4 participantes, R$ 10 mil e R$ 500 por mês).",
    ]
    for script in Script:
        results = {
            name: simulate(script, per, args.years) for name, per in POOLS.items()
        }
        lines += ["", f"== {script.value} ==", *table(results), ""]
        lines += issuance_table(results)
    text = "\n".join(lines) + "\n"
    args.out.parent.mkdir(exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
