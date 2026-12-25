"""O que a partida sabe hoje para precificar opções e contratos futuros."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.enum import AssetClass, FutureContract, IndicatorSeries, OptionKind
from backend.core.indicators import annual_index_rate
from backend.core.money import to_decimal
from backend.core.utils import required
from backend.features.derivatives import contracts, series
from backend.features.derivatives.book import SeriesKey
from backend.features.derivatives.pricing import (
    VOLATILITY_SESSIONS,
    option_price,
    stock_volatility,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

# Só ações e fundos de índice têm opções
OPTION_CLASSES = frozenset({AssetClass.STOCK, AssetClass.ETF})
# O Ibovespa sem dado há mais dias que isto deixa de ter contrato
INDEX_STALE_AFTER = timedelta(days=10)
# Parte do valor da ação que soma ao preço da opção na garantia da venda descoberta
STOCK_GUARANTEE_SHARE = Decimal("0.20")


class DerivativeMarket:
    """Preço, oscilação, juro e calendário no pregão atual."""

    def __init__(self, engine: SimulationEngine):
        self._engine = engine
        # A oscilação de cada ação no dia e os dias de pregão já consultados
        self._volatility: dict[tuple[str, date], Decimal | None] = {}
        self._trading_days: dict[date, bool] = {}

    @property
    def today(self) -> date:
        return self._engine.current_date

    def trades_on(self, day: date) -> bool:
        if day not in self._trading_days:
            self._trading_days[day] = self._engine.prices.trades_on(day)
        return self._trading_days[day]

    # =========================
    # Ações e opções
    # =========================

    def spot(self, ticker: str, *, opening: bool = False) -> Decimal | None:
        """O preço da ação agora; com `opening`, o de abertura do pregão."""
        candle = self._engine.matching_engine.market_data.get_last(ticker)
        if candle is None:
            return None
        return to_decimal(candle.open if opening else candle.close)

    def rate(self, day: date | None = None) -> Decimal:
        """O CDI do ano conhecido hoje, ou no pregão `day` (0.14 = 14%)."""
        return annual_index_rate(IndicatorSeries.CDI, day or self.today)

    def missing_sessions(self, ticker: str) -> int:
        """Quantos pregões de histórico faltam para a ação ter opções."""
        closes = self._engine.prices.closes(ticker, self.today, VOLATILITY_SESSIONS)
        return VOLATILITY_SESSIONS - len(closes)

    def has_options(self, ticker: str) -> bool:
        stock = self._engine.stocks.get(ticker)
        return stock is not None and stock.asset_class in OPTION_CLASSES

    def volatility(self, ticker: str, *, opening: bool = False) -> Decimal | None:
        """A oscilação dos últimos pregões; na abertura, a dos fechamentos até a véspera."""
        until = self.today - timedelta(days=1) if opening else self.today
        return self._volatility_until(ticker, until)

    def _volatility_until(self, ticker: str, until: date) -> Decimal | None:
        key = ticker, until
        if key not in self._volatility:
            # Um retorno a mais que os pregões da janela pede um fechamento a mais
            closes = self._engine.prices.closes(ticker, until, VOLATILITY_SESSIONS + 1)
            stock = self._engine.stocks.get(ticker)
            events = (
                []
                if stock is None or not closes
                else [
                    event
                    for event in self._engine.corporate_events(
                        self._engine.event_log.between(closes[0][0], until)
                    )
                    if event.stock_id == stock.id
                ]
            )
            self._volatility[key] = stock_volatility(closes, events)
        return self._volatility[key]

    def option_price(
        self,
        ticker: str,
        kind: OptionKind,
        strike: Decimal,
        expiry: date,
        spot: Decimal,
        *,
        opening: bool = False,
    ) -> Decimal:
        return option_price(
            kind,
            spot,
            strike,
            self.today,
            expiry,
            self.rate(),
            self.volatility(ticker, opening=opening) or Decimal(0),
        )

    def price_at(self, key: SeriesKey, spot: Decimal, day: date) -> Decimal:
        """O preço da opção no fechamento do pregão `day`, com a ação a `spot`."""
        return option_price(
            required(key.kind),
            spot,
            required(key.strike),
            day,
            key.expiry,
            self.rate(day),
            self._volatility_until(required(key.ticker), day) or Decimal(0),
        )

    def naked_guarantee(self, price: Decimal, spot: Decimal) -> Decimal:
        """A garantia de uma opção vendida sem as ações."""
        return price + spot * STOCK_GUARANTEE_SHARE

    def option_expiries(self) -> list[date]:
        return series.option_expiries(self.today, self.trades_on)

    def delisted(self, ticker: str) -> bool:
        """A ação saiu do mercado: hoje não há pregão dela nem haverá."""
        candle = self._engine.matching_engine.market_data.get_last(ticker)
        if candle is None or candle.price_date >= self.today:
            return False
        return not self._engine.prices.traded_after(ticker, self.today)

    # =========================
    # Contratos futuros
    # =========================

    def future_spot(self, contract: FutureContract) -> Decimal | None:
        """O Ibovespa (pontos) ou o dólar (R$) de hoje; nulo sem dado na data."""
        if contract is FutureContract.DOLLAR:
            start = repository.economic.get_history(
                IndicatorSeries.PTAX, stored=True
            ).start
            if start is None or start > self.today:
                return None
            return self._engine.dollar_today()
        history = repository.economic.get_history(
            IndicatorSeries.IBOV, self._engine.simulation_id
        )
        day = history.last_known_day(self.today)
        if day is None or self.today - day > INDEX_STALE_AFTER:
            return None
        return history.last_known(self.today)

    def future_rate(self, contract: FutureContract) -> Decimal:
        """O juro que corrige o preço até o vencimento: no dólar, o CDI menos o juro americano."""
        rate = self.rate()
        if contract is FutureContract.DOLLAR:
            rate -= annual_index_rate(IndicatorSeries.FED_FUNDS, self.today)
        return rate

    def future_price(self, contract: FutureContract, expiry: date) -> Decimal | None:
        """O preço do contrato hoje; no vencimento, o preço à vista."""
        spot = self.future_spot(contract)
        if spot is None:
            return None
        quoted = contracts.quoted_spot(contract, spot)
        if expiry <= self.today:
            return contracts.on_step(contract, quoted)
        return contracts.future_price(
            contract, quoted, self.today, expiry, self.future_rate(contract)
        )

    def future_expiries(self, contract: FutureContract) -> list[date]:
        return contracts.future_expiries(contract, self.today, self.trades_on)

    # =========================
    # Valor de uma posição
    # =========================

    def mid_price(
        self, key: SeriesKey, fallback: Decimal, *, opening: bool = False
    ) -> Decimal:
        """
        O preço do meio de uma série: o da opção ou o do contrato. Sem preço na data fica
        `fallback`. Na abertura do pregão o contrato vale o último acerto.
        """
        if key.contract is not None:
            if opening:
                return fallback
            price = self.future_price(key.contract, key.expiry)
            return fallback if price is None else price
        ticker = required(key.ticker)
        spot = self.spot(ticker, opening=opening)
        if spot is None:
            return fallback
        return self.option_price(
            ticker,
            required(key.kind),
            required(key.strike),
            key.expiry,
            spot,
            opening=opening,
        )
