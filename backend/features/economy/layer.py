"""
A camada que a partida põe por cima das séries guardadas: IPCA, SELIC, CDI e Ibovespa
ganham o efeito das medidas de gasto e das ligações da economia, e cada ação ganha o
nível da bolsa elevado ao beta dela. A SELIC é a que o governo fixou na última reunião
ou, sem decisão, a reação do Banco Central autônomo à inflação a mais; a bolsa cai com
a SELIC e o prêmio de risco a mais e sobe com o PIB acima da história. O mercado espera
a regra do Banco Central mais o afastamento que o presidente mostrou na última reunião:
o esperado se dilui no trimestre e a surpresa, a decisão menos o esperado, entra inteira
no dia em que a decisão passa a valer. As séries guardadas seguem como estavam.
"""

import math
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise
from typing import Protocol

from backend.core import repository
from backend.core.copom import next_meeting
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import AssetOrigin, IndicatorSeries
from backend.core.indicators import annual_index_rate, annualize_daily
from backend.core.periods import BUSINESS_DAYS_PER_YEAR, DAYS_PER_MONTH, MONTHS_PER_YEAR
from backend.core.rates import Percent
from backend.core.repository.economic import IndicatorHistory
from backend.features.economy.links import NO_LINK, LinkMonth
from backend.features.economy.monetary import (
    AutonomousBank,
    Monetary,
    SelicDecision,
    autonomous_decision,
)

# A SELIC reage com 1,5 ponto por ponto de inflação a mais (Banco Central autônomo)
SELIC_REACTION = 1.5
# A bolsa cai 2,9% por ponto de alta da SELIC ou do prêmio de risco: o esperado se espalha
# pelo trimestre e a surpresa do Copom entra inteira no dia
STOCKS_PER_SELIC = 0.029
STOCKS_WINDOW_MONTHS = 3
# A bolsa sobe 2,5% por ponto de PIB acima da história
STOCKS_PER_GDP = 2.5
# O nível da bolsa contra a série guardada segue a exponencial das forças até cair a 30% da
# história; dali para baixo a queda se comprime e o nível nunca cruza 5%
STOCKS_FLOOR_ONSET = 0.30
STOCKS_FLOOR = 0.05

# Janela do histórico, antes do início da partida, que mede o beta de cada ativo contra o Ibovespa
BETA_WINDOW_DAYS = 730
MIN_BETA_DAYS = 60
MAX_BETA = 3.0


def central_bank_reaction(inflation_points: float) -> float:
    """Os pontos de SELIC que o Banco Central soma pelos pontos de IPCA a mais."""
    return SELIC_REACTION * inflation_points


def months_to_days(months: float) -> int:
    """Os dias corridos de `months` meses, no mês médio do calendário."""
    return round(float(DAYS_PER_MONTH) * months)


def months_back(day: date, months: int) -> date:
    return day - timedelta(days=months_to_days(months))


def quarter_mean(points: Callable[[date], float], day: date) -> float:
    """A média de `points` no dia e um e dois meses antes: o mercado leva o trimestre para absorver."""
    return (
        sum(points(months_back(day, back)) for back in range(STOCKS_WINDOW_MONTHS))
        / STOCKS_WINDOW_MONTHS
    )


def annual_to_daily(annual: float) -> float:
    """Taxa diária em % de uma taxa anual em fração composta por 252 dias úteis."""
    return ((1 + annual) ** (1 / BUSINESS_DAYS_PER_YEAR) - 1) * 100


def soften_floor(exponent: float) -> float:
    """
    O expoente do nível da bolsa com o piso: igual a `exponent` até o limiar e, abaixo
    dele, uma curva que parte do limiar com a mesma inclinação (sem quina) e se achata
    rumo ao piso sem nunca alcançá-lo.
    """
    onset = math.log(STOCKS_FLOOR_ONSET)
    if exponent >= onset:
        return exponent
    floor = math.log(STOCKS_FLOOR)
    return floor + (onset - floor) * math.exp((exponent - onset) / (onset - floor))


@dataclass(frozen=True)
class StocksParts:
    """
    O nível da bolsa por causa, como expoente: o nível é e elevado à soma. Com o Banco
    Central autônomo, a SELIC que as medidas de gasto põem, a que a curva de Phillips
    põe, a que o juro real põe pela inflação dele, o risco fiscal (o prêmio) e o câmbio
    (a SELIC que o repasse do dólar põe). Com a SELIC do governo, ela pesa inteira em `selic`
    (a regra esperada, diluída no trimestre, e a surpresa do Copom, no dia) e as outras
    partes ficam só com o que não é SELIC. Por fim, o PIB acima da história.
    """

    spending: float
    phillips: float
    fiscal_risk: float
    gdp: float
    real_rate: float = 0.0
    selic: float = 0.0
    # O lucro menor das empresas pelo IR delas
    corporate: float = 0.0
    dollar: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.spending
            + self.phillips
            + self.fiscal_risk
            + self.gdp
            + self.real_rate
            + self.selic
            + self.corporate
            + self.dollar
        )


class Pressure(Protocol):
    """Os pontos de IPCA que as medidas de gasto somam, desde o primeiro dia em que algum vale."""

    def first_day(self) -> date | None: ...

    def inflation_points(self, day: date) -> float: ...


class Links(Protocol):
    """As ligações do último mês fechado antes de cada dia, desde o primeiro dia em que alguma vale."""

    def first_day(self) -> date | None: ...

    def links_on(self, day: date) -> LinkMonth: ...


# A alta total do preço das ações do (setor, segmento) no dia, em fração, já com a rampa e o teto
SectorBoost = Callable[[str, str, date], float]


@dataclass(frozen=True)
class StateFactors:
    """O que as estatais da partida fazem com o preço e o provento das ações.

    `founded` marca a ação fundada na partida, que tem preço e provento próprios e não segue a
    bolsa; `price` e `dividend` dão, no dia, o fator da ação importada, 1 sem ordem do governo.
    """

    founded: Callable[[str], bool]
    price: Callable[[str, date], float]
    dividend: Callable[[str, date], float]


class NoLinks:
    def first_day(self) -> date | None:
        return None

    def links_on(self, day: date) -> LinkMonth:
        return NO_LINK


class EconomyLayer:
    """O efeito do governo sobre as séries e os preços da partida; sem efeito nada muda."""

    def __init__(
        self,
        simulation_id: int,
        start: date,
        spending: Pressure,
        links: Links | None = None,
        monetary: Callable[[], Monetary] | None = None,
    ):
        self._simulation_id = simulation_id
        self._start = start
        self._spending = spending
        self._links: Links = links or NoLinks()
        self._monetary: Callable[[], Monetary] = monetary or AutonomousBank
        # Memória por dia. Quem lê sem a trava vê o dict antigo ou o novo: o refresh troca o
        # dict inteiro e cada dia entra numa escrita só, que é atômica
        self._spending_points: dict[date, float] = {}
        self._selic_points: dict[date, float] = {}
        # O afastamento de cada reunião, pelo dia dela
        self._gaps: dict[date, float] = {}
        # Os pontos que o Banco Central autônomo fixou em cada reunião, pelo dia dela
        self._autonomous: dict[date, float] = {}
        self._levels: dict[date, float] = {}
        self._dollars: dict[date, float] = {}
        self._values: dict[IndicatorSeries, dict[date, Decimal]] = {}
        # O dia que a partida alcançou: a série ajustada vale até ele, e os dias seguintes
        # chegam como guardados até a partida passar por eles. Sem horizonte, vale a série inteira
        self._horizon: date | None = None
        self._betas: dict[str, float] | None = None
        self._classification: dict[str, StockSegmentDTO] | None = None
        self._origins: dict[str, AssetOrigin] | None = None
        self._sector_boost: SectorBoost | None = None
        self._state: StateFactors | None = None

    def use_sector_boost(self, boost: SectorBoost) -> None:
        """As ações de um setor que o governo favorece (isenção, obra ou emenda) ganham a alta de `boost`."""
        self._sector_boost = boost

    def use_state_companies(self, factors: StateFactors) -> None:
        """O preço e o provento das ações de estatal passam a levar o efeito das ordens do presidente."""
        self._state = factors

    def refresh(self) -> None:
        """As medidas de gasto mudaram: as séries lidas de novo refazem todos os dias."""
        self._spending_points = {}
        self._selic_points = {}
        self._gaps = {}
        self._autonomous = {}
        self._levels = {}
        self._dollars = {}
        self._values = {}
        repository.economic.refresh_adjusted(self._simulation_id)

    def advance_to(self, day: date) -> None:
        """A partida chegou a `day`: as séries lidas de novo ganham o efeito até ele."""
        self._horizon = day
        repository.economic.refresh_adjusted(self._simulation_id)

    @contextmanager
    def reading_until(self, day: date) -> Generator[None]:
        """
        Dentro do bloco as séries valem até `day`, e depois o horizonte volta ao da partida.
        Quem lê um mês já passado paga só os dias até ele.
        """
        horizon = self._horizon
        self._horizon = day
        repository.economic.refresh_adjusted(self._simulation_id)
        try:
            yield
        finally:
            self._horizon = horizon
            repository.economic.refresh_adjusted(self._simulation_id)

    def refresh_from(self, day: date) -> None:
        """
        As ligações mudaram a partir de `day`: as séries lidas de novo refazem os dias
        dali até o horizonte. Cada dia depende só dele e dos anteriores, então os de antes valem.
        """
        self._selic_points = {
            d: v for d, v in self._selic_points.copy().items() if d < day
        }
        # O afastamento de uma reunião é medido no dia dela: o refresh que a reunião dispara,
        # a partir do dia seguinte, o preserva
        self._gaps = {d: v for d, v in self._gaps.copy().items() if d < day}
        self._autonomous = {d: v for d, v in self._autonomous.copy().items() if d < day}
        self._levels = {d: v for d, v in self._levels.copy().items() if d < day}
        self._dollars = {d: v for d, v in self._dollars.copy().items() if d < day}
        self._values = {
            series: {d: v for d, v in values.copy().items() if d < day}
            for series, values in self._values.copy().items()
        }
        repository.economic.refresh_adjusted(self._simulation_id)

    def first_day(self) -> date | None:
        days = [
            d
            for d in (
                self._spending.first_day(),
                self._links.first_day(),
                self._monetary().first_day(),
            )
            if d is not None
        ]
        return min(days, default=None)

    def spending_points(self, day: date) -> float:
        """Pontos de IPCA em 12 meses que as medidas de gasto somam no dia."""
        spending = self._spending_points.get(day)
        if spending is None:
            spending = self._spending.inflation_points(day)
            self._spending_points[day] = spending
        return spending

    def inflation_points(self, day: date) -> float:
        """Pontos de IPCA em 12 meses que o governo soma no dia: as medidas e as ligações."""
        return self.spending_points(day) + self._links.links_on(day).inflation_points

    def reading_points(self, day: date) -> float:
        """
        Pontos de IPCA em 12 meses que o Banco Central lê no dia: gasto, dólar, juros e
        desemprego, mais o efeito das estatais pela média dos últimos 12 meses fechados.
        O IPCA de 12 meses acumula um ano de preços, então a soltura do controle entra
        na leitura diluída no ano em que ela de fato soma. O degrau de preço do imposto
        sobre consumo fica de fora, e a reação responde à inflação que permanece.
        """
        link = self._links.links_on(day)
        state_month = float(link.state_inflation_points)
        return (
            self.inflation_points(day)
            - state_month
            + self._state_points_12m(link)
            - link.consumption_points
        )

    def _state_points_12m(self, last: LinkMonth) -> float:
        """A média dos pontos de IPCA das estatais nos 12 meses fechados até `last`."""
        total = 0.0
        link = last
        for _ in range(MONTHS_PER_YEAR):
            if link.month_end == date.min:
                break
            total += float(link.state_inflation_points)
            link = self._links.links_on(link.month_end)
        return total / MONTHS_PER_YEAR

    def reacts(self, day: date) -> bool:
        """A SELIC do dia é a do Banco Central autônomo: nenhuma reunião do governo vale ainda."""
        return self._monetary().selic_on(day) is None

    def selic_points(self, day: date) -> float:
        """Pontos de SELIC acima da série guardada no dia."""
        selic = self._selic_points.get(day)
        if selic is None:
            decided = self._monetary().selic_on(day)
            if decided is None:
                selic = self.autonomous_points(day)
            else:
                stored = annual_index_rate(IndicatorSeries.SELIC, day, stored=True)
                selic = float(decided - stored) * 100
            self._selic_points[day] = selic
        return selic

    def rule_points(self, day: date) -> float:
        """Pontos de SELIC acima da história que a regra do Banco Central pede no dia: o que o presidente bot decide."""
        return central_bank_reaction(self.reading_points(day))

    def autonomous_points(self, day: date) -> float:
        """
        Pontos de SELIC acima da história que o Banco Central autônomo mantém no dia: a
        decisão da última reunião antes dele, que vale do dia seguinte. Cada reunião, a
        partir da primeira depois de o efeito do governo começar, leva a regra do dia dela
        ao passo de 0,25, a até 1 ponto da decisão anterior; antes dela vale 0.
        """
        first = self.first_day()
        if first is None:
            return 0.0
        held = 0.0
        meeting = next_meeting(first)
        while meeting < day:
            decided = self._autonomous.get(meeting)
            if decided is None:
                decided = autonomous_decision(self.rule_points(meeting), held)
                self._autonomous[meeting] = decided
            held = decided
            meeting = next_meeting(meeting + timedelta(days=1))
        return held

    def _gap(self, decision: SelicDecision) -> float:
        """Os pontos que a decisão da reunião ficou acima da regra do dia dela."""
        gap = self._gaps.get(decision.day)
        if gap is None:
            stored = annual_index_rate(IndicatorSeries.SELIC, decision.day, stored=True)
            gap = float(decision.selic - stored) * 100 - self.rule_points(decision.day)
            self._gaps[decision.day] = gap
        return gap

    def surprise_points(self, day: date) -> float:
        """O afastamento da última reunião antes do dia: o que o mercado já espera do próximo; antes da primeira vale 0."""
        last = self._monetary().last_before(day)
        return 0.0 if last is None else self._gap(last)

    def expected_selic_points(self, day: date) -> float:
        """Pontos de SELIC acima da história que o mercado espera para a próxima reunião: a regra mais o afastamento da última."""
        return self.rule_points(day) + self.surprise_points(day)

    def level(self, day: date) -> float:
        """O nível da bolsa contra a série guardada."""
        if self.first_day() is None:
            return 1.0
        if day not in self._levels:
            self._levels[day] = math.exp(soften_floor(self.stocks_parts(day).total))
        return self._levels[day]

    def stocks_parts(self, day: date) -> StocksParts:
        """
        O expoente do nível da bolsa por causa. A SELIC esperada e o prêmio pesam pela média
        do trimestre e o PIB pelo desvio do último mês fechado. Cada dia do trimestre conta
        a SELIC de quem a decidia naquele dia. Com a SELIC do governo, a surpresa (o
        afastamento da última reunião) pesa inteira desde o dia em que a decisão vale.
        """
        links = self._links.links_on

        def reaction(points: Callable[[date], float]) -> Callable[[date], float]:
            return lambda d: central_bank_reaction(points(d)) if self.reacts(d) else 0.0

        def mean(points: Callable[[date], float]) -> float:
            return -STOCKS_PER_SELIC * quarter_mean(points, day)

        def expected(d: date) -> float:
            return 0.0 if self.reacts(d) else self.rule_points(d)

        return StocksParts(
            spending=mean(reaction(self.spending_points)),
            phillips=mean(reaction(lambda d: links(d).phillips_points)),
            fiscal_risk=mean(lambda d: links(d).premium_points),
            gdp=STOCKS_PER_GDP * float(links(day).gdp_gap),
            real_rate=mean(reaction(lambda d: links(d).rate_points)),
            selic=mean(expected) - STOCKS_PER_SELIC * self.surprise_points(day),
            corporate=links(day).corporate_points,
            dollar=mean(reaction(lambda d: links(d).dollar_inflation_points)),
        )

    # Contrato com o repositório das séries

    def adjust(
        self, series: IndicatorSeries, history: IndicatorHistory
    ) -> IndicatorHistory:
        first = self.first_day()
        if first is None or series.is_macro or series.is_expectation:
            return history
        known = self._values.get(series, {})
        horizon = self._horizon
        low = bisect_left(history.dates, first)
        high = (
            len(history.dates)
            if horizon is None
            else bisect_right(history.dates, horizon)
        )
        computed = {
            day: known[day]
            if day in known
            else self._adjusted(series, history.values[day], day)
            for day in history.dates[low:high]
        }
        self._values = {**self._values, series: computed}
        return IndicatorHistory(
            dates=history.dates, values={**history.values, **computed}
        )

    def _adjusted(self, series: IndicatorSeries, value: Decimal, day: date) -> Decimal:
        match series:
            case IndicatorSeries.IPCA:
                # A série é mensal em %: os pontos em 12 meses se dividem pelos meses
                return value + Decimal(str(round(self.inflation_points(day) / 12, 6)))
            case IndicatorSeries.SELIC | IndicatorSeries.CDI:
                annual = (
                    float(annualize_daily(Percent(value)))
                    + self.selic_points(day) / 100
                )
                return Decimal(str(round(annual_to_daily(annual), 6)))
            case IndicatorSeries.IBOV:
                return Decimal(str(round(float(value) * self.level(day), 2)))
            case _:
                # As séries do país (is_macro) e as do Focus chegam intactas
                return value

    def dollar_exponents(self, day: date) -> tuple[float, float]:
        """
        O desvio do dólar no dia, por causa: o do prêmio e o do juro real, cada um pela
        média do trimestre. O dólar da partida é o da história vezes e elevado à soma.
        """
        links = self._links.links_on
        return (
            quarter_mean(lambda d: links(d).dollar_premium, day),
            quarter_mean(lambda d: links(d).dollar_real_rate, day),
        )

    def dollar_factor(self, day: date) -> float:
        """O dólar da partida contra o da história."""
        if day not in self._dollars:
            self._dollars[day] = math.exp(sum(self.dollar_exponents(day)))
        return self._dollars[day]

    def founded(self, ticker: str) -> bool:
        """A ação é uma estatal fundada na partida."""
        return self._state is not None and self._state.founded(ticker)

    def stock_factor(self, ticker: str, day: date) -> float:
        """O quanto o efeito do governo move o preço da ação no dia: a bolsa, o setor e as ordens na estatal."""
        state = self._state
        if state is None:
            return self._market_factor(ticker, day)
        if self.founded(ticker):
            return 1.0
        return self._market_factor(ticker, day) * state.price(ticker, day)

    def dividend_factor(self, ticker: str, day: date) -> float:
        """O quanto o efeito do governo move o provento da ação no dia: a bolsa, o setor e a política de dividendos."""
        state = self._state
        if state is None:
            return self._market_factor(ticker, day)
        if state.founded(ticker):
            return 1.0
        return self._market_factor(ticker, day) * state.dividend(ticker, day)

    def _market_factor(self, ticker: str, day: date) -> float:
        # O ativo internacional anda só com o dólar: o nível da bolsa daqui e a alta
        # setorial não chegam a ele
        if self._is_foreign(ticker):
            return self.dollar_factor(day)
        level = self.level(day)
        market = 1.0 if level == 1.0 else level ** self._beta(ticker)
        return market * self._sector_factor(ticker, day)

    def _is_foreign(self, ticker: str) -> bool:
        # Sem ligações o dólar não se desvia: o preço não consulta a origem
        if self._links.first_day() is None:
            return False
        if self._origins is None:
            self._origins = repository.stock.get_origins()
        return self._origins.get(ticker) is AssetOrigin.FOREIGN

    def _sector_factor(self, ticker: str, day: date) -> float:
        """O preço a mais do setor favorecido pelo governo; sem alta no dia vale 1."""
        # Sem governo não há alta: o preço não consulta a classificação
        if self._sector_boost is None:
            return 1.0
        if self._classification is None:
            self._classification = repository.stock.get_classification()
        located = self._classification.get(ticker)
        if located is None:
            return 1.0
        return 1.0 + self._sector_boost(located.sector, located.segment, day)

    def _beta(self, ticker: str) -> float:
        if self._betas is None:
            self._betas = self._measure_betas()
        return self._betas.get(ticker, 1.0)

    def _measure_betas(self) -> dict[str, float]:
        """Beta de cada ação contra o Ibovespa nos dois anos anteriores à partida, nas séries guardadas."""
        end = self._start - timedelta(days=1)
        begin = end - timedelta(days=BETA_WINDOW_DAYS)
        reference = repository.economic.get_history(
            IndicatorSeries.IBOV, self._simulation_id, stored=True
        )
        market = _returns(
            {
                d: float(reference.values[d])
                for d in reference.dates
                if begin <= d <= end
            }
        )
        tickers = [stock.ticker for stock in repository.stock.get_stocks()]
        closes = repository.stock.get_closes_between(
            tickers, begin, end, self._simulation_id
        )
        return {ticker: beta_of(_returns(closes[ticker]), market) for ticker in tickers}


def _returns(levels: dict[date, float]) -> dict[date, float]:
    """Retorno de cada pregão contra o anterior."""
    days = sorted(levels)
    return {
        day: levels[day] / levels[previous] - 1
        for previous, day in pairwise(days)
        if levels[previous]
    }


def beta_of(asset: dict[date, float], market: dict[date, float]) -> float:
    """Quanto o ativo anda por ponto que o mercado anda: covariância ÷ variância do mercado nos dias em comum; 1 quando faltam dias."""
    common = [d for d in asset if d in market]
    if len(common) < MIN_BETA_DAYS:
        return 1.0
    xs = [market[d] for d in common]
    ys = [asset[d] for d in common]
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    variance = sum((x - mean_x) ** 2 for x in xs)
    if variance == 0:
        return 1.0
    covariance = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    return max(0.0, min(MAX_BETA, covariance / variance))
