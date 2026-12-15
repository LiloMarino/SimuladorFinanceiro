"""Os rumores antecipados: o gerador lê o futuro guardado e sorteia, por fato, o rumor, a antecedência e o desfecho."""

from collections import Counter
from collections.abc import Callable
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from backend.core.dto.candle import CandleDTO
from backend.core.enum import AssetClass, NewsType
from backend.core.repository.economic import IndicatorHistory
from backend.core.utils import next_business_day, subtract_business_days
from backend.features.newsroom import newsroom as newsroom_module
from backend.features.newsroom.market import MarketDay, Quote
from backend.features.newsroom.newsroom import Newsroom
from backend.features.newsroom.rumors import (
    MAX_LEAD,
    MIN_LEAD,
    Format,
    Outcome,
    Rumor,
    Rumors,
)
from backend.features.notifications.news import Headline

START = date(2021, 1, 4)
SESSIONS = 100
TICKERS = 20
SECTORS = ("Bancos", "Energia", "Varejo", "Saúde")
HISTORY = 126
# SELIC diária em % que compõe 14,75% e 14,25% ao ano em 252 dias úteis
DAILY_1475 = Decimal("0.0546124")
DAILY_1425 = Decimal("0.0528786")
# Pregões do mundo de teste em que o Copom mexe na SELIC
COPOM_SESSIONS = (25, 50, 75)
# Os pregões simulados: depois deles ainda há mais 10 de dado guardado
PLAYED = 60


def ticker_name(index: int) -> str:
    return f"TCK{index}"


def sector_of(index: int) -> str:
    return SECTORS[index % len(SECTORS)]


def jump_days() -> dict[int, tuple[int, bool]]:
    """Um movimento forte a cada 3 pregões: o ativo que roda e se foi alta."""
    return {
        session: ((session // 3) % TICKERS, (session // 3) % 2 == 0)
        for session in range(3, SESSIONS, 3)
    }


class World:
    """Um mercado guardado inteiro: o passado de cada ativo e o futuro que a partida ainda não jogou."""

    def __init__(self) -> None:
        self.days: list[date] = []
        day = START
        for _ in range(SESSIONS):
            self.days.append(day)
            day = next_business_day(day)
        self.jumps = jump_days()
        self.history: dict[str, list[float]] = {}
        self.path: dict[str, list[float]] = {}
        for index in range(TICKERS):
            ticker = ticker_name(index)
            # Oscilação normal de 0,2% para cada lado: o limite do movimento forte é o piso de 3%
            self.history[ticker] = [
                40.0 * (1 + 0.002 * (-1) ** i) for i in range(HISTORY)
            ]
            level = 40.0
            path = []
            for session in range(SESSIONS):
                jump = self.jumps.get(session)
                if jump is not None and jump[0] == index:
                    level *= 1.06 if jump[1] else 0.94
                path.append(level * (1 + 0.002 * (-1) ** session))
            self.path[ticker] = path
        daily = DAILY_1475
        values: dict[date, Decimal] = {}
        for session, day in enumerate(self.days):
            if session in COPOM_SESSIONS:
                daily = DAILY_1425 if daily == DAILY_1475 else DAILY_1475
            values[day] = daily
        self.selic = IndicatorHistory(dates=sorted(values), values=values)

    def reader(
        self, until: date | None = None
    ) -> Callable[[list[str], date, date], dict[str, dict[date, float]]]:
        """O leitor do banco: só devolve o que está guardado até `until`."""

        def read(
            tickers: list[str], start: date, end: date
        ) -> dict[str, dict[date, float]]:
            return {
                ticker: {
                    day: self.path[ticker][session]
                    for session, day in enumerate(self.days)
                    if start <= day <= end and (until is None or day <= until)
                }
                for ticker in tickers
            }

        return read

    def market(self, session: int) -> MarketDay:
        day = self.days[session]
        return MarketDay(
            day=day,
            previous=subtract_business_days(day, 1),
            quotes=[
                Quote(
                    ticker,
                    f"Empresa {ticker} S.A.",
                    AssetClass.STOCK,
                    sector_of(index),
                    self.path[ticker][session],
                )
                for index in range(TICKERS)
                if (ticker := ticker_name(index))
            ],
            closes={
                ticker: self.history[ticker] + self.path[ticker][:session]
                for ticker in self.history
            },
            selic=self.selic,
            ipca=IndicatorHistory(dates=[], values={}),
            ibov=IndicatorHistory(dates=[], values={}),
            real_until=None,
            simulation_id=1,
        )

    def stored_selic(self, until: date | None = None) -> IndicatorHistory:
        """A SELIC guardada, que também acaba onde o dado guardado acaba."""
        days = [day for day in self.selic.dates if until is None or day <= until]
        return IndicatorHistory(
            dates=days, values={day: self.selic.values[day] for day in days}
        )

    def lead(self, today: date, fact_day: date) -> int:
        lead, day = 0, today
        while day < fact_day:
            day = next_business_day(day)
            lead += 1
        return lead


WORLD = World()


def play(
    seed: int,
    sessions: range = range(PLAYED),
    until: date | None = None,
    copom: bool = True,
) -> list[tuple[date, Rumor]]:
    rumors = Rumors(seed, 1, WORLD.reader(until), copom=copom)
    selic = WORLD.stored_selic(until)
    out = []
    for session in sessions:
        market = WORLD.market(session)
        out.extend((market.day, rumor) for rumor in rumors.on_day(market, selic))
    return out


@pytest.fixture(scope="module")
def matches() -> dict[int, list[tuple[date, Rumor]]]:
    return {seed: play(seed) for seed in range(100)}


def test_the_lead_is_always_between_three_and_ten_sessions(matches):
    leads = [
        WORLD.lead(day, rumor.fact_day)
        for played in matches.values()
        for day, rumor in played
        if rumor.fact_day is not None
    ]

    assert leads
    assert min(leads) >= MIN_LEAD
    assert max(leads) <= MAX_LEAD
    # Todas as antecedências saem, não só as das pontas
    assert set(leads) == set(range(MIN_LEAD, MAX_LEAD + 1))


def test_the_outcomes_follow_sixty_twenty_five_and_fifteen_per_hundred(matches):
    counts = Counter(
        rumor.outcome for played in matches.values() for _, rumor in played
    )
    total = sum(counts.values())

    assert total > 1000
    assert counts[Outcome.CONFIRMED] / total == pytest.approx(0.60, abs=0.06)
    assert counts[Outcome.FALSE_ALARM] / total == pytest.approx(0.25, abs=0.06)
    assert counts[Outcome.CONTRARY] / total == pytest.approx(0.15, abs=0.06)


def test_about_half_of_the_big_moves_get_a_rumor(matches):
    # Só os fatos cujas 10 antecedências cabem nos pregões jogados
    facts = [session for session in WORLD.jumps if MAX_LEAD <= session < PLAYED]
    announced = sum(
        1
        for played in matches.values()
        for _, rumor in played
        if rumor.fact_day is not None
        and rumor.format is not Format.MACRO
        and WORLD.days.index(rumor.fact_day) in facts
    )

    share = announced / (len(matches) * len(facts))

    assert share == pytest.approx(0.5, abs=0.1)


def test_a_rumor_says_where_or_which_way_never_both(matches):
    for played in matches.values():
        for _, rumor in played:
            assert rumor.headline.news_type is NewsType.RUMOR
            if rumor.format is Format.SECTOR:
                assert rumor.rising is not None and rumor.sector is not None
                assert rumor.ticker is None
                assert rumor.headline.tickers == ()
            elif rumor.format is Format.ASSET:
                assert rumor.rising is None and rumor.sector is None
                assert rumor.ticker is not None
                assert rumor.headline.tickers == (rumor.ticker,)
            else:
                assert rumor.rising is None
                assert rumor.sector is None and rumor.ticker is None
                assert rumor.headline.tickers == ()


def test_the_contrary_outcome_only_comes_with_a_direction_and_points_the_other_way(
    matches,
):
    contrary = [
        (day, rumor)
        for played in matches.values()
        for day, rumor in played
        if rumor.outcome is Outcome.CONTRARY
    ]

    assert contrary
    for _, rumor in contrary:
        assert rumor.format is Format.SECTOR
        session = WORLD.days.index(rumor.fact_day)
        index, rose = WORLD.jumps[session]
        assert sector_of(index) == rumor.sector
        assert rumor.rising is not rose


def test_a_confirmed_rumor_is_followed_by_the_fact_it_announced(matches):
    confirmed = [
        rumor
        for played in matches.values()
        for _, rumor in played
        if rumor.outcome is Outcome.CONFIRMED
    ]

    assert {rumor.format for rumor in confirmed} == set(Format)
    for rumor in confirmed:
        session = WORLD.days.index(rumor.fact_day)
        if rumor.format is Format.MACRO:
            assert session in COPOM_SESSIONS
            continue
        index, rose = WORLD.jumps[session]
        if rumor.format is Format.ASSET:
            assert rumor.ticker == ticker_name(index)
        else:
            assert rumor.sector == sector_of(index)
            assert rumor.rising is rose


def test_a_false_alarm_names_a_target_where_nothing_big_happens_in_the_next_ten_sessions(
    matches,
):
    alarms = [
        (day, rumor)
        for played in matches.values()
        for day, rumor in played
        if rumor.outcome is Outcome.FALSE_ALARM
    ]

    assert alarms
    for today, rumor in alarms:
        assert rumor.fact_day is None
        ahead = range(WORLD.days.index(today) + 1, WORLD.days.index(today) + 11)
        moved = [WORLD.jumps[s][0] for s in ahead if s in WORLD.jumps]
        if rumor.format is Format.SECTOR:
            assert rumor.sector not in {sector_of(index) for index in moved}
        elif rumor.format is Format.ASSET:
            assert rumor.ticker not in {ticker_name(index) for index in moved}
        else:
            assert not any(s in COPOM_SESSIONS for s in ahead)


def test_the_same_seed_and_the_same_fact_give_the_same_rumor(matches):
    # Quem começa a olhar dois pregões depois encontra os mesmos fatos e os mesmos rumores
    later = play(7, range(2, PLAYED))

    first = {(day, rumor.headline.text, rumor.fact_day) for day, rumor in matches[7]}
    second = {(day, rumor.headline.text, rumor.fact_day) for day, rumor in later}

    assert first
    assert {item for item in first if item[0] >= WORLD.days[2]} == second
    assert play(7) == matches[7]


def test_two_seeds_over_the_same_period_give_different_false_alarms(matches):
    def alarms(seed: int) -> list[tuple[date, str]]:
        return [
            (day, rumor.headline.text)
            for day, rumor in matches[seed]
            if rumor.outcome is Outcome.FALSE_ALARM
        ]

    assert alarms(1) and alarms(2)
    assert alarms(1) != alarms(2)


def test_with_the_government_deciding_the_selic_there_is_no_copom_rumor(matches):
    # A SELIC guardada muda dentro da janela, e o Banco Central autônomo a anunciaria
    assert any(
        rumor.format is Format.MACRO
        for played in matches.values()
        for _, rumor in played
    )

    governed = [rumor for seed in range(60) for _, rumor in play(seed, copom=False)]

    assert governed
    assert all(rumor.format is not Format.MACRO for rumor in governed)
    assert {rumor.format for rumor in governed} == {Format.SECTOR, Format.ASSET}


def test_without_data_ahead_there_is_no_rumor_and_no_error():
    assert play(3, until=WORLD.days[0]) == []


def test_a_false_alarm_needs_the_whole_ten_session_window_with_data():
    # O guardado acaba cinco pregões depois de hoje: a janela de 10 não está inteira
    short = [
        rumor
        for seed in range(300)
        for _, rumor in play(seed, range(1), until=WORLD.days[5])
    ]
    full = [
        rumor
        for seed in range(300)
        for _, rumor in play(seed, range(1), until=WORLD.days[10])
    ]

    assert not [r for r in short if r.outcome is Outcome.FALSE_ALARM]
    assert [r for r in full if r.outcome is Outcome.FALSE_ALARM]
    # Os fatos que existem dentro do dado guardado ainda ganham rumor
    assert [r for r in short if r.fact_day is not None]
    assert all(r.fact_day <= WORLD.days[5] for r in short if r.fact_day)


def candle(ticker: str, close: float, price_date: date) -> CandleDTO:
    return CandleDTO(
        id=1,
        ticker=ticker,
        name="WEG S.A.",
        asset_class=AssetClass.STOCK,
        open=close,
        high=close,
        low=close,
        close=close,
        volume=1,
        price_date=price_date,
        change=0,
        change_pct=0,
    )


def test_the_newsroom_only_publishes_rumors_with_the_option_on(
    monkeypatch: pytest.MonkeyPatch,
):
    empty = IndicatorHistory(dates=[], values={})
    stored_reads: list[bool] = []

    def get_history(_series, _simulation_id=None, *, stored=False):
        stored_reads.append(stored)
        return WORLD.selic if stored else empty

    monkeypatch.setattr(
        newsroom_module.repository,
        "economic",
        SimpleNamespace(get_history=get_history),
    )
    monkeypatch.setattr(
        newsroom_module.repository,
        "stock",
        SimpleNamespace(
            get_closes_between=lambda tickers, start, end, _sim: WORLD.reader()(
                tickers, start, end
            )
        ),
    )

    def run(enabled: bool) -> list[Headline]:
        published: list[tuple[date, Headline]] = []
        room = Newsroom(
            1,
            dict,
            lambda day, headline: published.append((day, headline)),
            random_seed=1,
            rumors_enabled=enabled,
        )
        room._closes = {ticker: list(WORLD.history[ticker]) for ticker in WORLD.history}
        room.__dict__["_real_end"] = None
        for session in range(PLAYED):
            day = WORLD.days[session]
            room.on_tick(
                day,
                [
                    candle(ticker, WORLD.path[ticker][session], day)
                    for ticker in WORLD.path
                ],
            )
        return [headline for _, headline in published]

    off = run(False)
    assert not [h for h in off if h.news_type is NewsType.RUMOR]
    assert True not in stored_reads

    on = run(True)
    assert [h for h in on if h.news_type is NewsType.RUMOR]
    assert True in stored_reads
