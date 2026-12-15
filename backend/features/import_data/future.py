"""
Futuro gerado da Central de dados: a prévia, que gera sem gravar, e a gravação,
que troca o futuro comum pelo novo.

O gerador lê o histórico real uma vez por processo e é refeito só quando o real
muda, então cada mudança de controle na prévia custa só a geração.
"""

import logging
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from threading import Event, Lock

import numpy as np
import pandas as pd

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.generated_future import (
    DrawdownDTO,
    FutureParamsDTO,
    FuturePreviewDTO,
    FuturePreviewRequest,
    GeneratedFutureDTO,
    LevelChangeDTO,
    PeakDTO,
    PreviewPointDTO,
    PreviewSeriesDTO,
    SeriesStartDTO,
)
from backend.core.dto.series_coverage import SeriesKind
from backend.core.enum import (
    AssetClass,
    CorporateEventKind,
    IndicatorSeries,
    MarketRegime,
)
from backend.core.exceptions.http_exceptions import BadRequestError, ConflictError
from backend.core.repository.generated_future import GeneratedRows
from backend.core.runtime.realtime import notify
from backend.core.utils import (
    business_days_between,
    last_day_of_month,
    next_business_day,
)
from backend.features.economy import growth
from backend.features.import_data.synthetic import (
    PRICE_COLUMNS,
    AssetHistory,
    GeneratedSeries,
    MarketHistory,
    SeriesGenerator,
    to_annual,
)
from backend.features.realtime.schemas import FutureRecordingProgressEventDTO

logger = logging.getLogger(__name__)

# Cauda real mostrada antes do gerado na prévia, em meses: vale para a série
# diária e para a mensal
PREVIEW_REAL_MONTHS = 24
IPCA_WINDOW_MONTHS = 12
# O horizonte vai até o fim do ano que fica tantos anos depois do último dado real
# do Ibovespa; o seletor de ano do gerador usa o mesmo limite
MAX_FUTURE_YEARS = 30

# Os controles de cada futuro da rodada de muitos futuros: a rodada escolhe o prazo, a
# semente e, nos scripts, a temperatura; dois futuros de mesma semente e temperatura são
# o mesmo futuro. A tela e a rota ficam sempre na temperatura padrão.
ROUND_TEMPERATURE = 1.0
ROUND_INFLATION_LEVEL = 0.0
ROUND_SURGE_FREQUENCY = 0.0
ROUND_SURGE_INTENSITY = 6.0

_generator_lock = Lock()
_generator: tuple[tuple, SeriesGenerator] | None = None

_recording_lock = Lock()
_cancel_recording = Event()


class RecordingCancelledError(Exception):
    pass


def load_market_history() -> MarketHistory:
    """O real da série comum no formato do gerador, com o setor e o segmento de cada ativo."""
    classification = repository.stock.get_classification()
    stocks = {stock.id: stock for stock in repository.stock.get_stocks()}
    bars: dict[str, list[tuple]] = defaultdict(list)
    for ticker, *bar in repository.generated_future.get_real_prices():
        bars[ticker].append(tuple(bar))
    splits: dict[str, dict[date, float]] = defaultdict(dict)
    dividends: dict[str, dict[date, float]] = defaultdict(dict)
    for event in repository.corporate_event.get_real():
        target = splits if event.kind is CorporateEventKind.SPLIT else dividends
        target[stocks[event.stock_id].ticker][event.ex_date] = event.value
    assets = {}
    for ticker, rows in bars.items():
        frame = pd.DataFrame(rows, columns=["date", *PRICE_COLUMNS]).set_index("date")
        segment = classification.get(ticker)
        stock = repository.stock.get_by_ticker(ticker)
        assets[ticker] = AssetHistory(
            frame,
            segment=segment.segment if segment else None,
            sector=segment.sector if segment else None,
            asset_class=stock.asset_class if stock else None,
            currency=repository.stock.get_currency(ticker),
            splits=pd.Series(splits[ticker], dtype=float),
            dividends=pd.Series(dividends[ticker], dtype=float),
            pays_dividends=stock is None or stock.asset_class is not AssetClass.CRYPTO,
        )

    values: dict[str, list[tuple[date, Decimal]]] = defaultdict(list)
    for series, day, value in repository.generated_future.get_real_indicators():
        values[series].append((day, value))
    # O futuro gerado é do mercado, do juro americano e das séries mensais que seguem o
    # IPCA; o PIB, o desemprego e o dólar seguem o modelo da partida e as projeções do
    # Focus não têm futuro
    values = {
        series: rows
        for series, rows in values.items()
        if IndicatorSeries(series).has_generated_future
    }
    indicators = {
        IndicatorSeries(series): pd.Series(
            [float(value) for _, value in rows], index=[day for day, _ in rows]
        )
        for series, rows in values.items()
    }
    return MarketHistory(assets, indicators)


def get_generator() -> SeriesGenerator:
    """O gerador do real de agora; sem Ibovespa na base não há o que gerar."""
    global _generator
    fingerprint = repository.generated_future.get_real_fingerprint()
    with _generator_lock:
        if _generator is None or _generator[0] != fingerprint:
            try:
                built = SeriesGenerator(load_market_history())
            except ValueError as error:
                raise BadRequestError(
                    "Falta o Ibovespa na base: baixe os indicadores antes de gerar."
                ) from error
            _generator = (fingerprint, built)
        return _generator[1]


def round_params(
    until: date, seed: int, temperature: float = ROUND_TEMPERATURE
) -> FutureParamsDTO:
    """Os controles do futuro de uma semente da rodada de muitos futuros."""
    return FutureParamsDTO(
        until=until,
        seed=seed,
        temperature=temperature,
        inflation_level=ROUND_INFLATION_LEVEL,
        surge_frequency=ROUND_SURGE_FREQUENCY,
        surge_intensity=ROUND_SURGE_INTENSITY,
    )


def round_start(generator: SeriesGenerator) -> date:
    """O primeiro pregão de todo futuro da rodada: o seguinte ao último dia real do Ibovespa."""
    return next_business_day(generator.calendar_days[-1])


def round_end(start: date, years: int) -> date:
    """O último dia de um futuro da rodada de `years` anos."""
    return add_months(start, 12 * years)


def max_round_years(generator: SeriesGenerator) -> int:
    """O maior prazo de futuro que o gerador cobre: até o fim do horizonte de `MAX_FUTURE_YEARS`."""
    start = round_start(generator)
    last_year = generator.calendar_days[-1].year + MAX_FUTURE_YEARS
    years = 0
    while years < MAX_FUTURE_YEARS and round_end(start, years + 1).year <= last_year:
        years += 1
    return years


def round_rows(
    generator: SeriesGenerator,
    seed: int,
    until: date,
    temperature: float = ROUND_TEMPERATURE,
) -> list[GeneratedRows]:
    """O futuro da semente nas colunas das tabelas, com os controles da rodada."""
    return _rows(_generate(generator, round_params(until, seed, temperature), None))


def _generate(
    generator: SeriesGenerator, params: FutureParamsDTO, tickers: list[str] | None
) -> GeneratedSeries:
    ibov_end = generator.calendar_days[-1]
    if params.until <= ibov_end:
        raise BadRequestError(
            f"Escolha uma data depois de {ibov_end:%d/%m/%Y}, "
            "o último dado real do Ibovespa."
        )
    last_year = ibov_end.year + MAX_FUTURE_YEARS
    if params.until.year > last_year:
        raise BadRequestError(
            f"Escolha uma data até 31/12/{last_year}, "
            f"{MAX_FUTURE_YEARS} anos depois do último dado real do Ibovespa."
        )
    return generator.generate(
        params.until,
        seed=params.seed,
        temperature=params.temperature,
        inflation_level=params.inflation_level,
        surge_frequency=params.surge_frequency,
        surge_intensity=params.surge_intensity,
        tickers=tickers,
    )


# ----------------------------------------------------------------------
# Prévia


@dataclass(frozen=True)
class _Line:
    """Uma série como dias e valores, sem o índice do pandas."""

    days: list[date]
    values: np.ndarray

    @classmethod
    def of(cls, data: pd.Series | pd.DataFrame | None) -> "_Line":
        if data is None:
            return cls([], np.array([]))
        days = data.index.to_numpy().astype("datetime64[D]").tolist()
        return cls(days, np.asarray(data, dtype=float).ravel())

    def recent(self, months: int) -> "_Line":
        """Os últimos `months` meses da série, contados do último dia dela."""
        if not self.days:
            return self
        since = add_months(self.days[-1], -months)
        start = next((i for i, day in enumerate(self.days) if day > since), 0)
        return _Line(self.days[start:], self.values[start:])

    def points(self) -> list[PreviewPointDTO]:
        return [
            PreviewPointDTO(date=day, value=float(value))
            for day, value in zip(self.days, self.values, strict=True)
            if not np.isnan(value)
        ]


def _preview_series(key: str, real: _Line, generated: _Line) -> PreviewSeriesDTO:
    return PreviewSeriesDTO(
        key=key,
        real=real.recent(PREVIEW_REAL_MONTHS).points(),
        generated=generated.points(),
    )


def _annual_selic(daily: _Line) -> _Line:
    """SELIC em % ao ano a partir da taxa em % ao dia útil."""
    return _Line(daily.days, to_annual(daily.values) * 100)


def _ipca_12m(real: _Line, generated: _Line) -> tuple[_Line, _Line]:
    """IPCA acumulado em 12 meses, em %, no real e no gerado que o continua."""
    growth = 1 + np.concatenate([real.values, generated.values]) / 100
    accumulated = np.full(len(growth), np.nan)
    for i in range(IPCA_WINDOW_MONTHS - 1, len(growth)):
        accumulated[i] = (np.prod(growth[i - IPCA_WINDOW_MONTHS + 1 : i + 1]) - 1) * 100
    split = len(real.values)
    return (
        _Line(real.days, accumulated[:split]),
        _Line(generated.days, accumulated[split:]),
    )


def _last_value(line: _Line, day: date) -> float | None:
    """O último valor da série até `day`, inclusive; nulo antes do primeiro ponto ou em NaN."""
    index = bisect_right(line.days, day)
    if not index or np.isnan(line.values[index - 1]):
        return None
    return float(line.values[index - 1])


def _join(real: _Line, generated: _Line) -> _Line:
    """O real seguido do gerado que o continua."""
    return _Line(
        [*real.days, *generated.days], np.concatenate([real.values, generated.values])
    )


def _macro_preview(
    selic: _Line, ipca: _Line, ibov: _Line, start: date, until: date
) -> tuple[PreviewSeriesDTO, PreviewSeriesDTO]:
    """
    O PIB em 12 meses e o desemprego mês a mês, de `start` até `until`: o gravado onde a
    série cobre e, depois, o que a partida calcula com a SELIC em % ao ano, o IPCA de 12
    meses em % e o Ibovespa, cada um já com o real seguido do gerado.
    """

    def aim_on(month_end: date) -> growth.GrowthAim:
        now = _last_value(ibov, month_end)
        before = _last_value(
            ibov, month_end - timedelta(days=growth.STOCKS_WINDOW_DAYS)
        )
        return growth.aim_from(
            Decimal(_last_value(selic, month_end) or 0) / 100,
            Decimal(_last_value(ipca, month_end.replace(day=1)) or 0) / 100,
            Decimal(now / before - 1) if now is not None and before else None,
        )

    real: dict[str, list[PreviewPointDTO]] = {"gdp": [], "unemployment": []}
    new: dict[str, list[PreviewPointDTO]] = {"gdp": [], "unemployment": []}
    gdp, unemployment = growth.TREND, growth.NEUTRAL_UNEMPLOYMENT
    month_end = last_day_of_month(start)
    while month_end <= until:
        recorded_gdp = growth.recorded_growth(month_end)
        recorded_unemployment = growth.recorded_unemployment(month_end)
        gdp = (
            recorded_gdp
            if recorded_gdp is not None
            else growth.step_growth(gdp, aim_on(month_end).value)
        )
        unemployment = (
            recorded_unemployment
            if recorded_unemployment is not None
            else growth.step_unemployment(unemployment, gdp)
        )
        for key, value, recorded in (
            ("gdp", gdp, recorded_gdp),
            ("unemployment", unemployment, recorded_unemployment),
        ):
            (real if recorded is not None else new)[key].append(
                PreviewPointDTO(date=month_end, value=float(value * growth.HUNDRED))
            )
        month_end = last_day_of_month(month_end + timedelta(days=1))
    return (
        PreviewSeriesDTO(
            key=IndicatorSeries.GDP_GROWTH.value,
            real=real["gdp"],
            generated=new["gdp"],
        ),
        PreviewSeriesDTO(
            key=IndicatorSeries.UNEMPLOYMENT.value,
            real=real["unemployment"],
            generated=new["unemployment"],
        ),
    )


def _max_drawdown(start: float, generated: _Line) -> DrawdownDTO | None:
    """A maior queda do pico ao fundo no caminho que parte do último real."""
    levels = np.concatenate([[start], generated.values])
    drawdown = levels / np.maximum.accumulate(levels) - 1
    trough = int(np.argmin(drawdown))
    if drawdown[trough] >= 0:
        return None
    peak = int(np.argmax(levels[: trough + 1]))
    # A posição 0 é o último real, que vem antes do primeiro dia gerado
    days = [generated.days[0], *generated.days]
    return DrawdownDTO(
        value=float(drawdown[trough]), peak=days[peak], trough=days[trough]
    )


def _peak(generated: _Line, real: _Line) -> PeakDTO | None:
    """O ponto mais alto do gerado, ao lado do último valor real."""
    known = real.values[~np.isnan(real.values)]
    if not len(generated.values) or np.isnan(generated.values).all() or not len(known):
        return None
    top = int(np.nanargmax(generated.values))
    return PeakDTO(
        value=float(generated.values[top]),
        on=generated.days[top],
        today=float(known[-1]),
    )


def _series_starts(
    generator: SeriesGenerator,
) -> tuple[SeriesStartDTO, SeriesStartDTO | None]:
    """O primeiro dia gerado do Ibovespa e o da série que começa mais cedo, se outra."""
    ibov = SeriesStartDTO(
        key=IndicatorSeries.IBOV.value,
        start=next_business_day(generator.calendar_days[-1]),
    )
    last_days = {
        ticker: _Line.of(asset.bars["close"]).days[-1]
        for ticker, asset in generator.history.assets.items()
    } | {
        series.value: _Line.of(values).days[-1]
        for series, values in generator.indicators.items()
        if not series.is_monthly and series is not IndicatorSeries.FED_FUNDS
    }
    key = min(last_days, key=lambda k: last_days[k])
    laggard = SeriesStartDTO(key=key, start=next_business_day(last_days[key]))
    return ibov, laggard if laggard.start < ibov.start else None


def preview(request: FuturePreviewRequest) -> FuturePreviewDTO:
    generator = get_generator()
    if request.ticker and request.ticker not in generator.history.assets:
        raise BadRequestError(f"{request.ticker} não tem pregão real na base.")
    generated = _generate(
        generator, request, [request.ticker] if request.ticker else []
    )

    def real(series: IndicatorSeries) -> _Line:
        return _Line.of(generator.indicators.get(series))

    def new(series: IndicatorSeries) -> _Line:
        return _Line.of(generated.indicators.get(series))

    ibov_real, ibov = real(IndicatorSeries.IBOV), new(IndicatorSeries.IBOV)
    selic_real = _annual_selic(real(IndicatorSeries.SELIC))
    selic = _annual_selic(new(IndicatorSeries.SELIC))
    ipca_real, ipca = _ipca_12m(real(IndicatorSeries.IPCA), new(IndicatorSeries.IPCA))
    gdp_growth, unemployment = _macro_preview(
        _join(selic_real, selic),
        _join(ipca_real, ipca),
        _join(ibov_real, ibov),
        add_months(generator.calendar_days[-1], -PREVIEW_REAL_MONTHS),
        request.until,
    )

    asset = None
    if request.ticker and request.ticker in generated.assets:
        asset = _preview_series(
            request.ticker,
            _Line.of(generator.history.assets[request.ticker].bars["close"]),
            _Line.of(generated.assets[request.ticker]["close"]),
        )

    ibov_start, laggard_start = _series_starts(generator)
    start_level, end_level = float(ibov_real.values[-1]), float(ibov.values[-1])
    return FuturePreviewDTO(
        current_regime=MarketRegime[generator.current_regime.name],
        ibov_start=ibov_start,
        laggard_start=laggard_start,
        trading_days=business_days_between(generator.calendar_days[-1], request.until),
        assets=len(generator.history.assets),
        indicators=len(generator.indicators),
        ibov=_preview_series(IndicatorSeries.IBOV.value, ibov_real, ibov),
        asset=asset,
        selic=_preview_series(IndicatorSeries.SELIC.value, selic_real, selic),
        ipca_12m=_preview_series(IndicatorSeries.IPCA.value, ipca_real, ipca),
        fed_funds=_preview_series(
            IndicatorSeries.FED_FUNDS.value,
            real(IndicatorSeries.FED_FUNDS),
            new(IndicatorSeries.FED_FUNDS),
        ),
        gdp_growth=gdp_growth,
        unemployment=unemployment,
        ibov_change=LevelChangeDTO(
            change=end_level / start_level - 1,
            start=start_level,
            end=end_level,
            on=ibov.days[-1],
        ),
        max_drawdown=_max_drawdown(start_level, ibov),
        selic_peak=_peak(selic, selic_real),
        ipca_peak=_peak(ipca, ipca_real),
    )


# ----------------------------------------------------------------------
# Gravação


def _rows(generated: GeneratedSeries) -> list[GeneratedRows]:
    """O futuro nas colunas das tabelas; indicador como Decimal do valor já arredondado, provento junto da série do ativo."""
    series = []
    for indicator, values in generated.indicators.items():
        line = _Line.of(values)
        series.append(
            GeneratedRows(
                SeriesKind.INDICATOR,
                indicator.value,
                [
                    {"ref_date": day, "value": Decimal(str(value))}
                    for day, value in zip(line.days, line.values, strict=True)
                ],
            )
        )
    for ticker, bars in generated.assets.items():
        days = _Line.of(bars["close"]).days
        columns = {c: np.asarray(bars[c], dtype=float) for c in PRICE_COLUMNS}
        series.append(
            GeneratedRows(
                SeriesKind.STOCK,
                ticker,
                [
                    {
                        "price_date": day,
                        **{c: float(columns[c][i]) for c in PRICE_COLUMNS[:4]},
                        "volume": int(columns["volume"][i]),
                    }
                    for i, day in enumerate(days)
                ],
                events=[
                    {
                        "ex_date": event.ex_date,
                        "kind": event.kind.value,
                        "value": Decimal(str(event.value)),
                    }
                    for event in generated.events.get(ticker, [])
                ],
            )
        )
    return series


def _report_progress(series: str, done: int, total: int) -> None:
    if _cancel_recording.is_set():
        raise RecordingCancelledError
    notify(
        "future_recording_progress",
        FutureRecordingProgressEventDTO(
            series=series, done=done, total=total
        ).to_json(),
    )


def record(params: FutureParamsDTO) -> GeneratedFutureDTO:
    """
    Gera todas as séries e troca o futuro comum pelo novo. Cancelar ou falhar no
    meio desfaz a troca inteira: o futuro anterior, se havia, continua.
    """
    if not _recording_lock.acquire(blocking=False):
        raise ConflictError("Já há um futuro sendo gravado.")
    try:
        _cancel_recording.clear()
        generated = _generate(get_generator(), params, None)
        try:
            repository.generated_future.replace(
                params, _rows(generated), datetime.now(UTC), _report_progress
            )
        except RecordingCancelledError as error:
            raise ConflictError("Gravação cancelada: nada mudou na base.") from error
        finally:
            repository.economic.clear_cache()
        logger.info(
            "Futuro gravado até %s (semente %s).",
            f"{params.until:%d/%m/%Y}",
            params.seed,
        )
    finally:
        _recording_lock.release()

    future = repository.generated_future.get()
    if future is None:
        raise RuntimeError("O futuro gravado sumiu logo depois da gravação.")
    return future


def cancel_recording() -> None:
    """Interrompe a gravação em andamento antes da próxima série; sem gravação, nada muda."""
    if _recording_lock.locked():
        _cancel_recording.set()


def get_future() -> GeneratedFutureDTO | None:
    return repository.generated_future.get()
