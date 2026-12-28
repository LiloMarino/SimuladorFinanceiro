"""A parte comum das entidades-jogador ligadas ao motor: os mapas vivos, o PL do dia, o
formador de mercado, a vela da cota e o fechamento de cada pregão."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING, Any
from uuid import UUID

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.venture import (
    VentureDayDTO,
    VentureDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import OrderAction
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.maker_account import DayTrades
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.venture_account import VentureAccount
from backend.features.market_maker.candle import close_candle
from backend.features.market_maker.maker import MarketMaker
from backend.features.notifications.news import Headline
from backend.features.ventures.assembly import Assemblies
from backend.features.ventures.bankruptcy import Bankruptcy
from backend.features.ventures.buyback import Buybacks
from backend.features.ventures.founding import Founding
from backend.features.ventures.issuance import Issuances
from backend.features.ventures.offer import OfferOrders, OpeningOffer
from backend.features.ventures.payout import holder_payment
from backend.features.ventures.ranking_price import (
    RANKING_WINDOW,
    TradedDay,
    ranking_price,
)
from backend.features.ventures.rules import VentureRules
from backend.features.ventures.venture import (
    BOOK_PRICE_SESSIONS,
    Venture,
    nav_per_quota,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


class VentureMarket[V: Venture]:
    """As entidades de um tipo na partida. O que muda de um tipo para outro vem de `rules`.

    Cada entidade tem uma conta no motor, um papel na bolsa e um jogador na sala; a conta
    (`VentureAccount`) é a mesma que o formador de mercado, a oferta e a recompra movem.
    """

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        rules: VentureRules[V],
        participants: Callable[[], list[PlayerDTO]],
        publish: Callable[[date, Headline], None] | None = None,
    ) -> None:
        self.simulation_id = simulation_id
        self.engine = engine
        self.rules = rules
        # Os jogadores e bots da partida, lidos a cada consulta
        self.participants = participants
        self._publish = publish
        # As entidades vivas, por ticker, e as contas delas
        self.ventures: dict[str, V] = {}
        self.accounts: dict[str, VentureAccount] = {}
        # As que saíram do mercado, por id
        self.closed: dict[int, VentureDTO] = {}
        self.founding = Founding(self)
        self.bankruptcy = Bankruptcy(self)
        self.maker = MarketMaker(engine.matching_engine, engine.broker.maker_accounts)
        self.offer_orders = OfferOrders(engine.matching_engine, self.accounts)
        self.offer = OpeningOffer(self)
        self.issuance = Issuances(self)
        self.buyback = Buybacks(self)
        self.assemblies: Assemblies[V, Any] = Assemblies(self)
        engine.ventures.subscribe(self)

    # =========================
    # Consultas
    # =========================

    def get(self, ticker: str) -> V:
        return self.ventures[ticker]

    def find(self, ticker: str) -> V | None:
        """A entidade dona do ticker, ou nulo quando ele é de outro papel."""
        return self.ventures.get(ticker)

    def by_id(self, venture_id: int) -> V:
        venture = self.find_by_id(venture_id)
        if venture is None:
            noun = self.rules.words.venture
            raise NotFoundError(f"{noun.name.capitalize()} não encontrad{noun.ending}")
        return venture

    def find_by_id(self, venture_id: int) -> V | None:
        return next(
            (v for v in self.ventures.values() if v.terms.id == venture_id), None
        )

    def runs_a_venture(self, player_id: int) -> bool:
        """Se o jogador comanda uma entidade do tipo."""
        return any(
            venture.terms.manager_player_id == player_id
            for venture in self.ventures.values()
        )

    def of_client(self, client_id: UUID) -> V | None:
        """A entidade dona da conta `client_id` no motor."""
        for venture in self.ventures.values():
            if venture.account.client_id == client_id:
                return venture
        return None

    @property
    def client_ids(self) -> list[UUID]:
        """As contas das entidades no motor."""
        return [venture.account.client_id for venture in self.ventures.values()]

    @property
    def listed_count(self) -> int:
        """Quantas entidades do livro têm a cota na bolsa."""
        return sum(venture.listed for venture in self.ventures.values())

    def holding_accounts(self, venture: V) -> list[UUID]:
        """As contas que podem ter cota da entidade: jogadores, bots, as outras entidades do
        livro e as de fora que o tipo aponta."""
        accounts = [player.client_id for player in self.participants()]
        accounts += [c for c in self.client_ids if c != venture.account.client_id]
        accounts += self.rules.outside_holders()
        return accounts

    def holders(self, venture: V) -> list[tuple[UUID, Decimal]]:
        """Quem tem cota na corretora, com a posição de cada um. O formador não tem posição: as
        cotas dele moram na conta da entidade."""
        broker = self.engine.broker
        holders: list[tuple[UUID, Decimal]] = []
        for client_id in self.holding_accounts(venture):
            position = broker.get_positions(client_id).get(venture.ticker)
            if position is not None and position.size > 0:
                holders.append((client_id, position.size))
        return holders

    def pay_per_quota(
        self,
        venture: V,
        per_quota: Decimal,
        charge: Callable[[UUID, Decimal], None],
    ) -> tuple[Decimal, Decimal]:
        """Paga `per_quota` a cada cota: provento aos cotistas e caixa sintético ao formador,
        com o total tirado por `charge` do caixa da entidade. Devolve o total e a parte do
        formador."""
        account = venture.account
        payments = [
            (client_id, holder_payment(quotas, per_quota))
            for client_id, quotas in self.holders(venture)
        ]
        maker_payment = holder_payment(account.maker_quotas, per_quota)
        total = sum((amount for _, amount in payments), maker_payment)
        if total > 0:
            charge(account.client_id, total)
            account.receive_yield(maker_payment)
            for client_id, amount in payments:
                if amount > 0:
                    self.engine.pay_dividend(client_id, venture.ticker, amount)
        return total, maker_payment

    def net_worth(self, client_id: UUID) -> Decimal:
        """O patrimônio líquido da conta; o caixa que as ordens pendentes seguram é dela."""
        balance = self.engine.balance_sheet(client_id)
        return (
            balance.total_cash
            + self.engine.broker.reserved_cash_of(client_id)
            + balance.total_equity
            + balance.total_fixed
            - balance.total_debt
        )

    def nav(self, venture: V) -> Decimal | None:
        """O PL por cota pelo balanço da carteira da entidade, com o caixa que as ordens
        pendentes seguram: ele ainda é patrimônio dela."""
        client_id = venture.account.client_id
        balance = self.engine.balance_sheet(client_id)
        return nav_per_quota(
            balance.total_cash + self.engine.broker.reserved_cash_of(client_id),
            balance.total_equity,
            balance.total_fixed,
            balance.total_debt,
            venture.account.quotas,
        )

    def price(self, venture: V) -> Decimal | None:
        """O preço da cota no mercado: o último negócio de hoje, senão o último fechamento."""
        today = venture.account.day
        return today.close if today.open is not None else venture.market_close

    def reference_price(self, venture: V, nav: Decimal, today: date) -> Decimal:
        """O preço em volta do qual a cota negocia hoje, o da regra do tipo.

        Com o emissor vendendo a preço fixo, ele é o teto: a cota está à venda por ele no livro.
        """
        price = self.rules.reference_price(venture, nav, today)
        if venture.account.offer_remaining is not None:
            price = min(price, venture.issuance.price if venture.issuance else nav)
        return price

    def listed_candles(self, today: date) -> list[CandleDTO]:
        """A última vela de cada cota listada, da memória do motor.

        A cota que ainda não fechou pregão desde a estreia ou desde a retomada ganha a vela
        plana do dia: ao último fechamento, ou ao PL na estreia.
        """
        candles = []
        for venture in self.ventures.values():
            if not venture.listed or venture.nav is None:
                continue
            stock = self.engine.stocks[venture.ticker]
            last = self.engine.matching_engine.market_data.get_last(venture.ticker)
            if last is None:
                candles.append(self._flat_candle(venture, venture.nav, today))
                continue
            change = last.close - last.open
            candles.append(
                CandleDTO(
                    **stock.model_dump(),
                    open=last.open,
                    high=last.high,
                    low=last.low,
                    close=last.close,
                    volume=last.volume,
                    price_date=last.price_date,
                    change=round(change, 2),
                    change_pct=change / last.open if last.open else 0,
                )
            )
        return candles

    # =========================
    # Entrada no motor
    # =========================

    def account_of(self, terms: VentureDTO) -> VentureAccount:
        return VentureAccount(
            client_id=terms.client_id,
            cash_events=self.rules.cash_events,
            quotas=terms.quotas,
            maker_quotas=terms.maker_quotas,
            maker_cash=terms.maker_cash,
            offer_remaining=terms.offer_remaining,
            on_maker_trade=partial(self._maker_traded, terms.ticker),
        )

    def resume_date(self) -> date:
        """O primeiro dia que o tick ainda vai processar: o gravado dele em diante é refeito."""
        return self.engine.current_date + timedelta(days=1)

    def rewind(self, terms: VentureDTO, history: int) -> list[VentureDayDTO]:
        """Volta o gravado da entidade ao último dia processado e devolve os pregões dela: os
        últimos `history`, ou os da janela do preço de ranking quando ela é maior.

        A retomada desfaz as ordens abertas: a recompra em aberto fica cancelada.
        """
        after = self.resume_date()
        repository.venture.drop_days_from(terms.id, after)
        repository.venture.drop_offer_sales_from(terms.id, after)
        repository.venture.cancel_open_buybacks(terms.id)
        return repository.venture.days(terms.id, after, max(RANKING_WINDOW, history))

    def register(self, venture: V, days: list[VentureDayDTO]) -> None:
        """Põe a entidade no motor: conta, carteira, cota no catálogo, a janela do preço de
        ranking e a emissão aberta. `days` são os de `rewind`."""
        terms = venture.terms
        account = venture.account
        today = self.engine.current_date
        venture.days = [
            TradedDay(d.traded_quantity, d.traded_value) for d in days[-RANKING_WINDOW:]
        ]
        venture.closes = repository.venture.closes(
            self.simulation_id, terms.stock_id, today, BOOK_PRICE_SESSIONS
        )
        issuance = next(
            (i for i in repository.venture.issuances(terms.id) if i.closed_on is None),
            None,
        )
        venture.issuance = issuance
        venture.issuance_rights = {
            right.player_id: right
            for right in (
                repository.venture.issuance_rights(issuance.id) if issuance else []
            )
        }
        # Na sobra da emissão aberta, o saldo à venda é o que as vendas dela não levaram
        if issuance is not None and venture.issuance_phase(today) == "leftover":
            left = issuance.quotas - issuance.sold
            account.offer_remaining = left if left > 0 else None
            venture.terms = terms.model_copy(
                update={"offer_remaining": account.offer_remaining}
            )
        self.ventures[terms.ticker] = venture
        self.publish_balances(venture)
        self.accounts[terms.ticker] = account
        self.engine.broker.maker_accounts[terms.ticker] = account
        SimulationManager.add_fund_players({terms.client_id: terms.player_id})
        SimulationManager.add_fund_names({terms.client_id: terms.name})
        self.register_quota(terms)

    def retire(self, terms: VentureDTO) -> None:
        """A entidade já encerrada fica só com o registro e a cota no catálogo. A conta dela
        segue resolvendo para o jogador dela, como quando ela sai no meio da partida."""
        SimulationManager.add_fund_players({terms.client_id: terms.player_id})
        self.closed[terms.id] = terms
        self.register_quota(terms)

    def leave(self, venture: V) -> None:
        """A entidade encerrada sai dos mapas vivos e guarda só o registro."""
        ticker = venture.ticker
        self.ventures.pop(ticker, None)
        self.accounts.pop(ticker, None)
        self.engine.broker.maker_accounts.pop(ticker, None)
        self.engine.ranking_prices.pop(ticker, None)
        self.rules.on_leave(venture)
        self.closed[venture.terms.id] = venture.terms

    def register_quota(self, terms: VentureDTO) -> None:
        """A cota da entidade, viva ou encerrada, fica no catálogo do motor com a classe do tipo: o histórico dela (IR, extrato, relatórios) a lê por ali."""
        self.engine.add_created_stock(
            StockDTO(
                id=terms.stock_id,
                ticker=terms.ticker,
                name=terms.name,
                asset_class=self.rules.asset_class,
            )
        )

    # =========================
    # Pregão
    # =========================

    def revalue(self, venture: V) -> None:
        """O PL por cota de agora e o preço de ranking dele, que já vale na carteira de quem tem a cota."""
        venture.nav = self.nav(venture)
        if venture.nav is not None:
            self.engine.ranking_prices[venture.ticker] = ranking_price(
                venture.days, venture.nav
            )

    def open_day(self, venture: V, today: date) -> Decimal | None:
        """A abertura do pregão: o PL por cota e, com a cota listada, a emissão, as ordens do
        formador e do emissor e a vela do dia. Devolve o PL por cota; nulo sem cota em circulação.
        """
        nav = self.nav(venture)
        if nav is None:
            return None
        venture.nav = nav
        self.engine.ranking_prices[venture.ticker] = ranking_price(venture.days, nav)
        if venture.listed:
            self.buyback.sync(venture)
            self.issuance.advance(venture, today)
            self.refresh_orders(venture, today)
            self._seed_candle(venture, nav, today)
        return nav

    def close_day(self, venture: V, nav: Decimal, today: date) -> CandleDTO:
        """Fecha o pregão da cota listada: vela, fechamento do dia, preço de ranking, oferta e
        emissão que chegaram ao fim. Quem chama grava a entidade depois de somar o que é do tipo.
        """
        trades = venture.account.take_day()
        stock = self.engine.stocks[venture.ticker]
        candle = close_candle(
            stock,
            today,
            trades,
            venture.last_close,
            nav,
            idle_close=self.reference_price(venture, nav, today),
        )
        venture.closes = [*venture.closes, candle.close][-BOOK_PRICE_SESSIONS:]
        venture.days = [*venture.days, TradedDay(trades.quantity, trades.value)][
            -RANKING_WINDOW:
        ]
        ranking = ranking_price(venture.days, nav)
        self.engine.ranking_prices[venture.ticker] = ranking

        self.engine.save_candle(candle)
        repository.venture.save_day(
            venture.terms.id,
            VentureDayDTO(
                day=today,
                nav=nav,
                quotas=venture.account.quotas,
                traded_quantity=trades.quantity,
                traded_value=trades.value,
                ranking_price=ranking,
                payable=self.rules.payable(venture),
                loan_debt=self.engine.credit_book.loan_debt(
                    venture.account.client_id, today
                ),
            ),
        )
        self.engine.update_market_data([candle])
        self.offer.close_if_over(venture, today)
        self.issuance.close_if_over(venture, today)
        return candle

    def end_day(self, venture: V, today: date) -> None:
        """O que o fechamento faz depois da vela: a assembleia apurada e a recompra acertada."""
        self.assemblies.advance(venture, today)
        self.buyback.sync(venture)

    def refresh_orders(self, venture: V, today: date) -> None:
        """A escada do formador, em volta do preço de referência do dia, e a ordem de venda do
        emissor: ao PL do dia na oferta de abertura, ao preço fixo do anúncio na sobra da emissão."""
        if venture.nav is None:
            return
        issuance = venture.issuance
        fair_value = float(issuance.price) if issuance else float(venture.nav)
        selling = venture.account.offer_remaining is not None
        self.maker.refresh(
            venture.ticker,
            float(self.reference_price(venture, venture.nav, today)),
            venture.account.quotas,
            today,
            bid_ceiling=fair_value if selling else None,
            bid_budget=self.rules.maker_budget(venture),
        )
        self.offer_orders.refresh(venture.ticker, fair_value, today)

    def _flat_candle(self, venture: V, nav: Decimal, today: date) -> CandleDTO:
        """A vela sem negócio do dia: o último fechamento, ou o PL na estreia."""
        stock = self.engine.stocks[venture.ticker]
        return close_candle(stock, today, DayTrades(), venture.last_close, nav)

    def _seed_candle(self, venture: V, nav: Decimal, today: date) -> None:
        """A vela plana da cota sem vela na memória do motor, para os bots do pregão a verem.

        A vela de verdade do pregão a substitui no fechamento.
        """
        if self.engine.matching_engine.market_data.get_last(venture.ticker) is None:
            self.engine.update_market_data([self._flat_candle(venture, nav, today)])

    # =========================
    # Estado e avisos
    # =========================

    def record_offer_sale(
        self,
        ticker: str,
        buyer_player_id: int | None,
        quotas: Decimal,
        price: Decimal,
    ) -> None:
        """Grava a venda da oferta no dia dela, junto das cotas emitidas; a que zera o saldo
        fecha a oferta nesse mesmo dia."""
        venture = self.ventures[ticker]
        today = self.engine.current_date
        issuance = venture.issuance
        repository.venture.record_offer_sale(
            venture.terms.id,
            VentureOfferSaleDTO(
                day=today,
                buyer_player_id=buyer_player_id,
                quotas=quotas,
                price=price,
                issuance_id=venture.offer_issuance_id,
            ),
        )
        if issuance is not None:
            # A venda da sobra soma na emissão; quem a encerra é o fim do pregão
            self.issuance.add_sold(venture, quotas)
        elif venture.account.offer_remaining is None:
            self.offer.mark_closed(venture, today)
        self.save(venture)

    def publish_balances(self, venture: V) -> None:
        """O que a entidade deve e o que tem a receber fora da carteira entram na conta dela no motor, e o balanço os soma."""
        client_id = venture.account.client_id
        self.engine.venture_payables[client_id] = self.rules.payable(venture)
        self.engine.venture_receivables[client_id] = self.rules.receivables(venture)

    def save(self, venture: V) -> None:
        """Passa a conta aos termos e grava a entidade."""
        account = venture.account
        venture.terms = venture.terms.model_copy(
            update={
                "quotas": account.quotas,
                "maker_quotas": account.maker_quotas,
                "maker_cash": account.maker_cash,
                "offer_remaining": account.offer_remaining,
            }
        )
        self.publish_balances(venture)
        self.rules.save(venture)

    def announce(self, day: date, headline: Headline) -> None:
        if self._publish is not None:
            self._publish(day, headline)

    def _maker_traded(self, ticker: str, action: OrderAction, value: Decimal) -> None:
        self.rules.on_maker_trade(self.ventures[ticker], action, value)
