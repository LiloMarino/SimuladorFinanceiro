"""
Os rumores antecipados: a cada pregão D olha os 3 a 10 pregões seguintes nas séries
guardadas, acha os fatos que o noticiário reconheceria (movimento forte de um ativo e
decisão do Copom) e sorteia, por fato, se há rumor, com quantos pregões de antecedência
e como ele termina: confirmado, alarme falso ou seguido do movimento contrário.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from enum import Enum
from random import Random

from backend.core.enum import NewsType
from backend.core.repository.economic import IndicatorHistory
from backend.core.utils import next_business_day, subtract_business_days
from backend.features.newsroom.companies import (
    MOVER_CLASSES,
    NORMAL_MOVE_WINDOW,
    find_strong_moves,
    reported_moves,
)
from backend.features.newsroom.macro import copom_change
from backend.features.newsroom.market import MarketDay, Quote
from backend.features.newsroom.text import pick, short_name
from backend.features.notifications.news import Headline

# A antecedência do rumor, em pregões antes do fato
MIN_LEAD = 3
MAX_LEAD = 10
# A fração dos fatos que ganha rumor: a ausência de rumor não garante calmaria
RUMOR_SHARE = 0.5
# Dos rumores de fato real, a fração seguida do movimento contrário: 15 de cada 75
CONTRARY_SHARE = 0.2
# Alarmes falsos para cada rumor de fato real: 25 de cada 75
FALSE_PER_REAL = 1 / 3
# Quantos dias corridos de futuro cada leitura do banco traz além da janela
PREFETCH_DAYS = 90

# Lê os fechamentos guardados de cada ativo entre duas datas, o futuro incluído
type ClosesReader = Callable[[list[str], date, date], dict[str, dict[date, float]]]


class Outcome(Enum):
    CONFIRMED = "CONFIRMED"
    FALSE_ALARM = "FALSE_ALARM"
    CONTRARY = "CONTRARY"


class Format(Enum):
    """Ou o rumor diz onde, ou diz para onde: nunca os dois."""

    # Um setor com direção
    SECTOR = "SECTOR"
    # Um ativo sem direção
    ASSET = "ASSET"
    # A decisão do Copom sem direção
    MACRO = "MACRO"


SECTOR_UP = (
    "{sector}: analistas veem espaço para alta no setor",
    "{sector}: mercado aposta em valorização do setor",
    "{sector}: operadores falam em fôlego para o setor",
)
SECTOR_DOWN = (
    "{sector}: analistas veem risco de queda no setor",
    "{sector}: mercado teme desvalorização do setor",
    "{sector}: operadores falam em pressão sobre o setor",
)
ASSET_TEXTS = (
    "Mudanças na diretoria da {name} circulam no mercado",
    "Mercado comenta possível anúncio da {name}",
    "Operadores falam em novidade na {name}",
)
MACRO_TEXTS = (
    "Mercado fala em Copom fora do esperado na próxima reunião",
    "Operadores veem surpresa do Copom no horizonte",
    "Bastidores apontam decisão do Copom fora do consenso",
)
DEKS = (
    "Comentário de mercado, sem confirmação.",
    "Fala-se entre os operadores; nada foi anunciado.",
    "Rumor que circula no mercado, ainda sem confirmação.",
)


@dataclass(frozen=True)
class Rumor:
    """Um rumor pronto, com o que o sorteio decidiu sobre ele."""

    headline: Headline
    outcome: Outcome
    format: Format
    # Só o formato de setor tem direção; verdadeiro é alta
    rising: bool | None
    sector: str | None
    ticker: str | None
    # O dia do fato que o rumor anuncia; nulo no alarme falso, que não anuncia nada
    fact_day: date | None


@dataclass(frozen=True)
class Fact:
    """Um fato que o noticiário reconheceria no dia `day`."""

    day: date
    # Distingue o fato de qualquer outro e alimenta o sorteio: o ativo ou "copom"
    target: str
    quote: Quote | None
    # Só o movimento forte tem direção; verdadeiro é alta
    rising: bool | None

    @property
    def key(self) -> str:
        return f"{self.day:%Y-%m-%d}:{self.target}"


@dataclass(frozen=True)
class DayFacts:
    """O que acontece num pregão futuro, olhando para a frente."""

    # Os fatos que entrariam no jornal: os movimentos até o limite do pregão e o Copom
    reported: tuple[Fact, ...] = ()
    # Todo ativo e todo setor que passou do limiar de movimento forte, publicado ou não
    moved_tickers: frozenset[str] = frozenset()
    moved_sectors: frozenset[str] = frozenset()
    copom: bool = False


class Rumors:
    """
    O gerador de rumores de uma partida. O sorteio de cada fato nasce da semente da
    partida e da chave do fato (dia e alvo), então a mesma semente e o mesmo fato dão
    sempre o mesmo rumor, qualquer que seja o pregão em que o gerador o encontre.
    """

    def __init__(
        self,
        random_seed: int,
        simulation_id: int,
        read_closes: ClosesReader,
        *,
        copom: bool = True,
    ) -> None:
        # O Copom só entra nos rumores quando o Banco Central autônomo decide a SELIC
        self._copom = copom
        self._seed = random_seed
        self._simulation_id = simulation_id
        self._read_closes = read_closes
        # O último retrato de cada ativo, de onde saem nome, classe e setor dos pregões futuros
        self._quotes: dict[str, Quote] = {}
        # Os fechamentos guardados do futuro, lidos em blocos
        self._buffer: dict[str, dict[date, float]] = {}
        self._buffer_end: date | None = None
        self._buffer_tickers: frozenset[str] = frozenset()
        self._trading_days: list[date] = []
        # Os fatos de cada pregão futuro, achados uma vez quando o pregão entra na janela
        self._facts: dict[date, DayFacts] = {}

    def on_day(self, market: MarketDay, selic: IndicatorHistory) -> list[Rumor]:
        """Os rumores que saem no pregão de hoje; `selic` é a série guardada, sem o ajuste do governo."""
        today = market.day
        self._remember(market)
        window = _window(today)
        self._load(window)
        base = self._base_closes(market)
        for day in window:
            if day not in self._facts:
                self._facts[day] = self._facts_on(day, base, selic, market)
        self._facts = {day: facts for day, facts in self._facts.items() if day > today}

        rumors: list[Rumor] = []
        for lead, day in enumerate(window, start=1):
            if lead < MIN_LEAD:
                continue
            for fact in self._facts[day].reported:
                rumor = self._rumor_of(fact, lead)
                if rumor is not None:
                    rumors.append(rumor)
        false_alarm = self._false_alarm(market, window, selic)
        if false_alarm is not None:
            rumors.append(false_alarm)
        return _one_per_target(rumors)

    # --- Leitura do futuro ---

    def _remember(self, market: MarketDay) -> None:
        for quote in market.quotes:
            if quote.asset_class in MOVER_CLASSES:
                self._quotes[quote.ticker] = quote

    def _load(self, window: list[date]) -> None:
        """Garante os fechamentos guardados até o fim da janela; a leitura traz um bloco além dela."""
        tickers = frozenset(self._quotes)
        end = window[-1]
        if (
            self._buffer_end is not None
            and end <= self._buffer_end
            and tickers <= self._buffer_tickers
        ):
            return
        fetch_end = end + timedelta(days=PREFETCH_DAYS)
        self._buffer = self._read_closes(sorted(tickers), window[0], fetch_end)
        self._buffer_end = fetch_end
        self._buffer_tickers = tickers
        self._trading_days = sorted(
            {day for closes in self._buffer.values() for day in closes}
        )

    def _base_closes(self, market: MarketDay) -> dict[str, list[float]]:
        """Os fechamentos de cada ativo até hoje, inclusive: os últimos pregões da janela da oscilação normal mais o de agora."""
        keep = NORMAL_MOVE_WINDOW + 1
        base = {
            ticker: list(closes[-keep:])
            for ticker, closes in market.closes.items()
            if ticker in self._quotes
        }
        for quote in market.quotes:
            if quote.ticker in self._quotes:
                base.setdefault(quote.ticker, []).append(quote.close)
        return base

    def _facts_on(
        self,
        day: date,
        base: Mapping[str, list[float]],
        selic: IndicatorHistory,
        today: MarketDay,
    ) -> DayFacts:
        """Os fatos de um pregão futuro, pelos mesmos critérios do noticiário, olhando para a frente."""
        quotes: list[Quote] = []
        closes: dict[str, list[float]] = {}
        for ticker, quote in self._quotes.items():
            close = self._buffer.get(ticker, {}).get(day)
            if close is None:
                continue
            quotes.append(replace(quote, close=close))
            # Fechamentos de antes do dia: o passado da partida e o futuro até a véspera
            closes[ticker] = base.get(ticker, []) + [
                value
                for when, value in sorted(self._buffer.get(ticker, {}).items())
                if today.day < when < day
            ]
        future = MarketDay(
            day=day,
            previous=subtract_business_days(day, 1),
            quotes=quotes,
            closes=closes,
            selic=selic,
            ipca=today.ipca,
            ibov=today.ibov,
            real_until=None,
            simulation_id=self._simulation_id,
        )

        moves = find_strong_moves(future)
        reported = [
            Fact(day, move.quote.ticker, move.quote, move.change > 0)
            for move in reported_moves(moves)
        ]
        # Com a SELIC nas mãos do governo, o Copom não é um fato que o jornal antecipa
        copom = self._copom and copom_change(future) is not None
        if copom:
            reported.append(Fact(day, "copom", None, None))
        return DayFacts(
            reported=tuple(reported),
            moved_tickers=frozenset(move.quote.ticker for move in moves),
            moved_sectors=frozenset(
                move.quote.sector for move in moves if move.quote.sector is not None
            ),
            copom=copom,
        )

    # --- Sorteio ---

    def _rumor_of(self, fact: Fact, lead: int) -> Rumor | None:
        """O rumor do fato, quando o sorteio dá um e a antecedência sorteada é a de hoje."""
        # Todos os números saem do sorteio na mesma ordem, qualquer que seja o ramo
        draw = Random(f"{self._seed}:rumor:{fact.key}")
        has_rumor = draw.random() < RUMOR_SHARE
        drawn_lead = draw.randint(MIN_LEAD, MAX_LEAD)
        wants_contrary = draw.random() < CONTRARY_SHARE
        format_roll = draw.random()
        if not has_rumor or drawn_lead != lead:
            return None

        quote = fact.quote
        sector = quote.sector if quote is not None else None
        # O contrário só cabe no formato com direção: sem setor, o rumor se confirma
        contrary = wants_contrary and sector is not None
        if quote is None:
            options = [Format.MACRO]
        elif contrary:
            options = [Format.SECTOR]
        elif sector is not None:
            options = [Format.SECTOR, Format.ASSET]
        else:
            options = [Format.ASSET]
        chosen = options[int(format_roll * len(options))]

        text_seed = (self._seed, "rumor", fact.key)
        if chosen is Format.SECTOR and sector is not None and fact.rising is not None:
            # O rumor contrário aponta para o lado oposto ao do movimento que virá
            rising = not fact.rising if contrary else fact.rising
            headline = self._sector_headline(sector, rising, *text_seed)
            return Rumor(
                headline, _outcome(contrary), chosen, rising, sector, None, fact.day
            )
        if chosen is Format.ASSET and quote is not None:
            headline = self._asset_headline(quote, *text_seed)
            return Rumor(
                headline, Outcome.CONFIRMED, chosen, None, None, quote.ticker, fact.day
            )
        headline = self._macro_headline(*text_seed)
        return Rumor(
            headline, Outcome.CONFIRMED, Format.MACRO, None, None, None, fact.day
        )

    def _false_alarm(
        self, market: MarketDay, window: list[date], selic: IndicatorHistory
    ) -> Rumor | None:
        """
        O alarme falso de hoje, quando o sorteio dá um. A chance do dia segue os fatos
        que a janela tem: somada ao longo da partida, dá um alarme falso para cada três
        rumores de fato real. Só sai com a janela inteira coberta de dado, num alvo em
        que nenhum critério dispara nela.
        """
        if not self._window_has_data(window):
            return None
        pending = sum(
            len(self._facts[day].reported)
            for lead, day in enumerate(window, start=1)
            if lead >= MIN_LEAD
        )
        leads = MAX_LEAD - MIN_LEAD + 1
        chance = FALSE_PER_REAL * RUMOR_SHARE * pending / leads
        draw = Random(f"{self._seed}:false-alarm:{market.day:%Y-%m-%d}")
        if draw.random() >= chance:
            return None

        moved_tickers = frozenset().union(
            *(self._facts[d].moved_tickers for d in window)
        )
        moved_sectors = frozenset().union(
            *(self._facts[d].moved_sectors for d in window)
        )
        copom = any(self._facts[d].copom for d in window)
        traded = {
            ticker
            for ticker, closes in self._buffer.items()
            if any(day in closes for day in window)
        }
        sectors = sorted(
            {
                quote.sector
                for quote in self._quotes.values()
                if quote.sector is not None and quote.sector not in moved_sectors
            }
        )
        assets = sorted(
            ticker
            for ticker in self._quotes
            if ticker in traded and ticker not in moved_tickers
        )
        macro_clean = self._copom and not copom and self._selic_covers(selic, window)

        formats = list(Format)
        start = draw.randrange(len(formats))
        rising = draw.random() < 0.5
        picks = (draw.random(), draw.random())
        text_seed = (self._seed, "false-alarm", f"{market.day:%Y-%m-%d}")
        for offset in range(len(formats)):
            chosen = formats[(start + offset) % len(formats)]
            if chosen is Format.SECTOR and sectors:
                sector = sectors[int(picks[0] * len(sectors))]
                headline = self._sector_headline(sector, rising, *text_seed)
                return Rumor(
                    headline, Outcome.FALSE_ALARM, chosen, rising, sector, None, None
                )
            if chosen is Format.ASSET and assets:
                ticker = assets[int(picks[1] * len(assets))]
                headline = self._asset_headline(self._quotes[ticker], *text_seed)
                return Rumor(
                    headline, Outcome.FALSE_ALARM, chosen, None, None, ticker, None
                )
            if chosen is Format.MACRO and macro_clean:
                headline = self._macro_headline(*text_seed)
                return Rumor(
                    headline, Outcome.FALSE_ALARM, chosen, None, None, None, None
                )
        return None

    def _window_has_data(self, window: list[date]) -> bool:
        """A janela inteira tem dado: o guardado segue até o último pregão dela ou além."""
        return bool(self._trading_days) and self._trading_days[-1] >= window[-1]

    def _selic_covers(self, selic: IndicatorHistory, window: list[date]) -> bool:
        """A SELIC guardada segue até o último pregão da janela, o que dá para saber se o Copom mexe nela."""
        traded = [day for day in self._trading_days if day <= window[-1]]
        return bool(traded) and selic.end is not None and selic.end >= traded[-1]

    # --- Texto ---

    @staticmethod
    def _sector_headline(sector: str, rising: bool, *seed: object) -> Headline:
        text = pick(SECTOR_UP if rising else SECTOR_DOWN, *seed)
        return Headline(
            NewsType.RUMOR, text.format(sector=sector), pick(DEKS, *seed, "dek")
        )

    @staticmethod
    def _asset_headline(quote: Quote, *seed: object) -> Headline:
        name = short_name(quote.name, quote.ticker)
        return Headline(
            NewsType.RUMOR,
            pick(ASSET_TEXTS, *seed).format(name=name),
            pick(DEKS, *seed, "dek"),
            (quote.ticker,),
        )

    @staticmethod
    def _macro_headline(*seed: object) -> Headline:
        return Headline(
            NewsType.RUMOR, pick(MACRO_TEXTS, *seed), pick(DEKS, *seed, "dek")
        )


def _window(today: date) -> list[date]:
    """Os 10 pregões depois de hoje."""
    days: list[date] = []
    day = today
    for _ in range(MAX_LEAD):
        day = next_business_day(day)
        days.append(day)
    return days


def _outcome(contrary: bool) -> Outcome:
    return Outcome.CONTRARY if contrary else Outcome.CONFIRMED


def _one_per_target(rumors: list[Rumor]) -> list[Rumor]:
    """Um rumor por alvo no dia: dois sobre o mesmo setor, ativo ou o Copom se contradiriam ou se repetiriam."""
    seen: set[tuple[Format, str | None]] = set()
    kept: list[Rumor] = []
    for rumor in rumors:
        key = (rumor.format, rumor.sector or rumor.ticker)
        if key not in seen:
            seen.add(key)
            kept.append(rumor)
    return kept
