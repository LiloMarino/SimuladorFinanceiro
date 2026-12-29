import math
from bisect import bisect_left
from collections import defaultdict
from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import TypeVar

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.core.dto.daily_equity_flow import DailyEquityFlowDTO
from backend.core.dto.stock_price_history import StockPriceHistoryDTO
from backend.core.enum import VENTURE_ASSET_CLASSES, AssetClass
from backend.core.money import to_decimal
from backend.core.utils import business_days_between, subtract_business_days
from backend.features.variable_income.price_catalog import (
    AVERAGE_VOLUME_WINDOW,
    PriceCatalog,
)

# O preço nunca chega a zero, por maior que seja a venda acumulada
MIN_FACTOR = 0.01
# O menor preço que a ação escalada mostra: um centavo
MIN_PRICE = 0.01

CandleRow = TypeVar("CandleRow", bound=CandleDTO)
PriceRow = TypeVar("PriceRow", bound=CandleDTO | StockPriceHistoryDTO)


def impact(quantity: Decimal, average_volume: float, k: float) -> float:
    """
    Deslocamento relativo do preço, com o sinal da quantidade: k * √(|quantidade| ÷ volume médio).
    Ex.: k = 0,02 e quantidade = 10% do volume médio → +0,63%.
    """
    if quantity == 0 or average_volume <= 0:
        return 0.0
    return math.copysign(
        k * math.sqrt(float(abs(quantity)) / average_volume), float(quantity)
    )


def decay(age: int, decay_days: int) -> float:
    """
    Fração do impacto que resta `age` pregões depois do primeiro dia afetado: (1 - age/T)².
    Vale 1 no primeiro dia, cai rápido no começo e zera em T.
    """
    if not 0 <= age < decay_days:
        return 0.0
    return (1 - age / decay_days) ** 2


# Fração do volume médio diário usada no exemplo da prévia
PREVIEW_VOLUME_SHARE = 0.10
# O volume médio do exemplo da prévia, em ações
PREVIEW_AVERAGE_VOLUME = 1_000_000


def preview_curve(k: float, decay_days: int) -> list[float]:
    """
    O impacto de uma compra de `PREVIEW_VOLUME_SHARE` do volume médio em cada pregão
    afetado: o primeiro dia e o efeito até sumir, em `decay_days + 1` pontos.
    """
    first_day = impact(
        Decimal(round(PREVIEW_VOLUME_SHARE * PREVIEW_AVERAGE_VOLUME)),
        PREVIEW_AVERAGE_VOLUME,
        k,
    )
    return [first_day * decay(age, decay_days) for age in range(decay_days + 1)]


class PriceImpact:
    """
    Deslocamento do preço histórico causado pelas ordens dos jogadores.

    O fator de um ativo num dia é 1 + a soma dos impactos ainda ativos. Cada impacto vem
    da quantidade líquida (compras - vendas) de um dia inteiro, então fatiar uma ordem em
    várias execuções não muda nada e compra e venda iguais entre jogadores se anulam. Uma
    ordem afeta só os pregões seguintes ao dela, e o efeito volta ao histórico em T pregões.

    Os eventos de renda variável são a fonte da verdade: o impacto é sempre recalculado
    a partir deles. A quantidade líquida de cada dia dos últimos T pregões vive na memória,
    abastecida a cada execução por `record`; uma simulação retomada a lê do banco uma vez,
    na criação, e reconstrói os mesmos preços. O volume médio vem do catálogo de preços da
    partida, quando ele cobre a janela.
    """

    def __init__(
        self,
        simulation_id: int,
        enabled: bool,
        k: float,
        decay_days: int,
        *,
        prices: PriceCatalog | None = None,
        resume_from: date | None = None,
    ):
        self.simulation_id = simulation_id
        self.enabled = enabled
        self.k = k
        self.decay_days = decay_days
        self._prices = prices
        # A quantidade líquida (compras - vendas) de cada ativo por dia, na janela de T pregões
        self._flows: dict[str, dict[date, Decimal]] = {}
        if enabled and resume_from is not None:
            since = subtract_business_days(resume_from, decay_days)
            for flow in repository.event.get_daily_equity_flow(simulation_id, since):
                self._flows.setdefault(flow.ticker, {})[flow.flow_date] = flow.quantity
        self._factors: dict[str, float] = {}
        # O fator de um dia só depende das ordens dos dias anteriores, que o flush grava
        # antes do refresh: calculado uma vez, ele vale pelo resto da partida
        self._factors_by_day: dict[date, dict[str, float]] = {}
        self._earlier_days: dict[str, dict[date, float]] = {}
        self._average_volumes: dict[tuple[str, date], float] = {}
        # O pregão corrente: os dias antes dele têm o efeito do governo guardado
        self._today: date | None = None
        self._market_by_day: dict[str, dict[date, float]] = {}
        # A classe de um ticker que existe não muda na partida
        self._asset_classes: dict[str, AssetClass] = {}

    def record(self, ticker: str, day: date, quantity: Decimal) -> None:
        """A execução de `day` entra na quantidade líquida do ativo: a compra soma e a venda subtrai."""
        if not self.enabled or self._is_venture_quota(ticker):
            return
        days = self._flows.setdefault(ticker, {})
        days[day] = days.get(day, Decimal(0)) + quantity

    def refresh(self, today: date) -> None:
        """Recalcula o fator de cada ativo em `today` a partir da quantidade líquida dos últimos T pregões."""
        self._today = today
        if not self.enabled:
            return

        since = subtract_business_days(today, self.decay_days)
        flows_by_ticker: dict[str, list[DailyEquityFlowDTO]] = {}
        for ticker, days in list(self._flows.items()):
            for day in [day for day in days if day < since]:
                del days[day]
            if not days:
                del self._flows[ticker]
                continue
            flows = [
                DailyEquityFlowDTO(ticker=ticker, flow_date=day, quantity=quantity)
                for day, quantity in sorted(days.items())
                if quantity != 0
            ]
            if flows:
                flows_by_ticker[ticker] = flows

        if flows_by_ticker and self._prices is not None:
            self._prices.cover(today)
        self._factors = {
            ticker: self._factor_on(flows, today)
            for ticker, flows in flows_by_ticker.items()
            if not self.priced_by_book(ticker)
        }
        self._factors_by_day[today] = self._factors

    def factor(self, ticker: str, day: date) -> float:
        """O fator do ativo no dia corrente: o das ordens, calculado no último `refresh`, vezes o efeito do governo na bolsa."""
        return self._factors.get(ticker, 1.0) * self._market(ticker, day)

    def apply(self, candle: CandleRow) -> CandleRow:
        """Candle do dia corrente escalado pelo `factor` do ativo."""
        return _scale(candle, self.factor(candle.ticker, candle.price_date))

    def apply_history(
        self, ticker: str, history: list[StockPriceHistoryDTO]
    ) -> list[StockPriceHistoryDTO]:
        """Histórico com o fator de cada dia, igual ao que foi negociado naquele dia."""
        factors = self.factors_on(ticker, [row.price_date for row in history])
        return [_scale(row, factors[row.price_date]) for row in history]

    def scale_closes(
        self, ticker: str, closes: list[tuple[date, Decimal]]
    ) -> list[Decimal]:
        """Os fechamentos com o fator de cada dia, no preço do candle que a partida mostrou."""
        factors = self.factors_on(ticker, [day for day, _ in closes])
        return [
            close
            if factors[day] == 1.0
            else to_decimal(_scaled_price(float(close), factors[day]))
            for day, close in closes
        ]

    def factors_on(self, ticker: str, days: list[date]) -> dict[date, float]:
        """Fator do ativo em cada um dos `days`, reconstruído dos eventos persistidos."""
        if self.priced_by_book(ticker):
            return dict.fromkeys(days, 1.0)
        orders = self._orders_factors(ticker, days)
        return {day: orders[day] * self._government_effect(ticker, day) for day in days}

    def factors_for(
        self, days_by_ticker: Mapping[str, list[date]]
    ) -> dict[str, dict[date, float]]:
        """O `factors_on` de vários ativos de uma vez: os fluxos das ordens saem numa leitura só."""
        self._load_orders_factors(days_by_ticker)
        return {
            ticker: self.factors_on(ticker, days)
            for ticker, days in days_by_ticker.items()
        }

    def _load_orders_factors(self, days_by_ticker: Mapping[str, list[date]]) -> None:
        if not self.enabled:
            return
        flows_by_ticker: dict[str, list[DailyEquityFlowDTO]] = defaultdict(list)
        for flow in repository.event.get_daily_equity_flow(self.simulation_id):
            flows_by_ticker[flow.ticker].append(flow)
        self._load_average_volumes(
            [flow for flows in flows_by_ticker.values() for flow in flows]
        )
        for ticker, days in days_by_ticker.items():
            earlier = self._earlier_days.setdefault(ticker, {})
            flows = flows_by_ticker.get(ticker, [])
            for day in days:
                if day not in self._factors_by_day and day not in earlier:
                    earlier[day] = self._factor_on(flows, day) if flows else 1.0

    def _orders_factors(self, ticker: str, days: list[date]) -> dict[date, float]:
        """Só o efeito das ordens: os dias sem refresh saem dos eventos, uma vez cada."""
        if not self.enabled or self.priced_by_book(ticker):
            return dict.fromkeys(days, 1.0)

        earlier = self._earlier_days.setdefault(ticker, {})
        missing = [
            day
            for day in days
            if day not in self._factors_by_day and day not in earlier
        ]
        if missing:
            flows = repository.event.get_daily_equity_flow(
                self.simulation_id, ticker=ticker
            )
            self._load_average_volumes(flows)
            for day in missing:
                earlier[day] = self._factor_on(flows, day) if flows else 1.0
        return {
            day: self._factors_by_day[day].get(ticker, 1.0)
            if day in self._factors_by_day
            else earlier[day]
            for day in days
        }

    def priced_by_book(self, ticker: str) -> bool:
        """O preço nasce do livro de ofertas (estatal fundada e papel de entidade de jogador): o fator das ordens e o do governo valem 1."""
        return repository.economic.is_founded(
            self.simulation_id, ticker
        ) or self._is_venture_quota(ticker)

    def _is_venture_quota(self, ticker: str) -> bool:
        # A cota nasce no meio da partida: o ticker fora do mapa pede uma releitura
        if ticker not in self._asset_classes:
            self._asset_classes = repository.stock.get_asset_classes(self.simulation_id)
        return self._asset_classes.get(ticker) in VENTURE_ASSET_CLASSES

    def _market(self, ticker: str, day: date) -> float:
        """O efeito das medidas do governo na bolsa vale com o impacto das ordens ligado ou não."""
        if self.priced_by_book(ticker):
            return 1.0
        return self._government_effect(ticker, day)

    def _government_effect(self, ticker: str, day: date) -> float:
        """O efeito de um dia que já passou depende só de fluxos anteriores a ele: sai uma vez por (ativo, dia), e o dia corrente é lido a cada chamada."""
        if self._today is None or day >= self._today:
            return repository.economic.stock_factor(self.simulation_id, ticker, day)
        past = self._market_by_day.setdefault(ticker, {})
        if day not in past:
            past[day] = repository.economic.stock_factor(
                self.simulation_id, ticker, day
            )
        return past[day]

    def _factor_on(self, flows: list[DailyEquityFlowDTO], on: date) -> float:
        # Os fluxos vêm em ordem de data: os ativos em `on` são os T pregões logo antes
        # dele, e somá-los na mesma ordem dá o mesmo fator que percorrer todos
        end = bisect_left(flows, on, key=lambda flow: flow.flow_date)
        start = end
        while (
            start > 0
            and business_days_between(flows[start - 1].flow_date, on) <= self.decay_days
        ):
            start -= 1

        active = flows[start:end]
        self._load_average_volumes(active)
        total = 0.0
        for flow in active:
            # O primeiro pregão depois da ordem tem idade 0
            remaining = decay(
                business_days_between(flow.flow_date, on) - 1, self.decay_days
            )
            if remaining > 0:
                average_volume = self._average_volumes[(flow.ticker, flow.flow_date)]
                total += impact(flow.quantity, average_volume, self.k) * remaining
        return max(1 + total, MIN_FACTOR)

    def _load_average_volumes(self, flows: list[DailyEquityFlowDTO]) -> None:
        """O volume médio do dia de cada fluxo ainda sem ele: o catálogo da partida, e o banco, uma consulta por ativo, onde a memória não cobre."""
        missing: dict[str, list[date]] = defaultdict(list)
        for flow in flows:
            key = (flow.ticker, flow.flow_date)
            if key in self._average_volumes:
                continue
            average = (
                self._prices.average_volume(*key) if self._prices is not None else None
            )
            if average is None:
                missing[flow.ticker].append(flow.flow_date)
            else:
                self._average_volumes[key] = average
        for ticker, days in missing.items():
            averages = repository.stock.get_average_volumes(
                ticker, days, AVERAGE_VOLUME_WINDOW, simulation_id=self.simulation_id
            )
            self._average_volumes.update(
                ((ticker, day), average) for day, average in averages.items()
            )


def _scale(row: PriceRow, factor: float) -> PriceRow:
    """Multiplica OHLC pelo fator, no centavo e com piso de um centavo; volume é o histórico."""
    if factor == 1.0:
        return row

    update: dict[str, float] = {
        field: _scaled_price(getattr(row, field), factor)
        for field in ("open", "high", "low", "close")
    }
    if isinstance(row, CandleDTO):
        # change_pct é uma razão entre preços do mesmo dia: o fator se cancela
        update["change"] = round(update["close"] - update["open"], 2)
    return row.model_copy(update=update)


def _scaled_price(price: float, factor: float) -> float:
    """O preço escalado no centavo; um preço positivo não arredonda a zero."""
    scaled = round(price * factor, 2)
    return max(scaled, MIN_PRICE) if price > 0 else scaled
