from bisect import bisect_right
from collections import defaultdict
from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from operator import itemgetter

import pandas as pd
from sqlalchemy import bindparam, delete, func, or_, select, true, union, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Row
from sqlalchemy.orm import Session, aliased, selectinload

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.candle import CandleDTO
from backend.core.dto.generated_future import ReplacedGeneratedDTO
from backend.core.dto.price_bar import PriceBar
from backend.core.dto.sector import SectorDTO, StockSegmentDTO
from backend.core.dto.series_coverage import OriginCoverageDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.stock_details import StockDetailsDTO
from backend.core.dto.stock_price_history import StockPriceHistoryDTO
from backend.core.dto.ticker_profile import TickerProfileDTO
from backend.core.enum import (
    AssetClass,
    AssetOrigin,
    Currency,
    DataOrigin,
)
from backend.core.models.models import (
    ChartDrawings,
    EventDerivative,
    EventEquity,
    HouseRecommendations,
    News,
    NewsStocks,
    Sectors,
    Segments,
    Stock,
    StockCorporateEvent,
    StockPriceHistory,
    StrategyLog,
    TickerProfile,
)
from backend.core.repository.generated_swap import (
    drop_generated,
    freeze_generated,
    mark_real_advanced,
    swap_generated_for_real,
)
from backend.core.repository.memory_future import MemoryFuture
from backend.core.repository.series_version import series_view
from backend.core.repository.stock_scope import catalog_only, visible_in, visible_to


def _price_bars(rows: Sequence[Row[Stock, StockPriceHistory]]) -> list[PriceBar]:
    """As linhas de (ativo, preço) em barras, com um só `StockDTO` por ativo."""
    stocks: dict[int, StockDTO] = {}
    bars: list[PriceBar] = []
    for stock, price in rows:
        dto = stocks.setdefault(stock.id, StockDTO.from_model(stock))
        bars.append(
            PriceBar(
                dto,
                price.price_date,
                price.open,
                price.high,
                price.low,
                price.close,
                price.volume,
            )
        )
    return bars


def _by_stock_and_day(bar: PriceBar) -> tuple[int, date]:
    return bar.stock.id, bar.price_date


def _memory_stocks(
    session: Session, memory: MemoryFuture, simulation_id: int | None
) -> dict[str, StockDTO]:
    """Os ativos importados que o futuro da memória cobre, por ticker."""
    stocks = session.scalars(
        select(Stock).where(
            Stock.id.in_(list(memory.stock_ids.values())),
            Stock.asset_class != AssetClass.FUND.value,
            visible_to(simulation_id),
        )
    )
    return {stock.ticker: StockDTO.from_model(stock) for stock in stocks}


class StockRepository:
    @transactional
    def add_stock(
        self,
        session: Session,
        ticker: str,
        name: str,
        asset_class: AssetClass,
        currency: Currency = Currency.BRL,
        origin: AssetOrigin = AssetOrigin.DOMESTIC,
        simulation_id: int | None = None,
    ) -> StockDTO:
        """O ativo do catálogo, ou o criado na partida quando `simulation_id` vem."""
        stock = Stock(
            ticker=ticker,
            name=name,
            asset_class=asset_class.value,
            currency=currency.value,
            origin=origin.value,
            simulation_id=simulation_id,
        )
        session.add(stock)
        session.flush()
        return StockDTO.from_model(stock)

    @transactional
    def get_currency(self, session: Session, ticker: str) -> Currency | None:
        value = session.execute(
            select(Stock.currency).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        return Currency(value) if value else None

    @transactional
    def set_currency(self, session: Session, stock_id: int, currency: Currency) -> None:
        session.execute(
            update(Stock).where(Stock.id == stock_id).values(currency=currency.value)
        )

    @transactional
    def save_real_prices(
        self,
        session: Session,
        stock_id: int,
        rows: list[StockPriceHistory],
        overwrite: bool = False,
    ) -> ReplacedGeneratedDTO | None:
        """
        Grava pregões reais. `overwrite` troca o histórico comum inteiro, gerado
        junto; sem ele, o real ocupa o lugar do gerado nos dias que cobre.
        """
        if not rows:
            return None
        same_stock = [StockPriceHistory.stock_id == stock_id]
        real_end = max(row.price_date for row in rows)
        replaced = None
        if overwrite:
            freeze_generated(session, StockPriceHistory, same_stock)
            if drop_generated(session, StockPriceHistory, same_stock) is not None:
                mark_real_advanced(session, real_end)
            event_stock = [StockCorporateEvent.stock_id == stock_id]
            freeze_generated(session, StockCorporateEvent, event_stock)
            drop_generated(session, StockCorporateEvent, event_stock)
            session.execute(
                delete(StockPriceHistory).where(
                    *same_stock, StockPriceHistory.simulation_id.is_(None)
                )
            )
        else:
            replaced = swap_generated_for_real(
                session, StockPriceHistory, same_stock, real_end
            )
            swap_generated_for_real(
                session,
                StockCorporateEvent,
                [StockCorporateEvent.stock_id == stock_id],
                real_end,
            )
        session.add_all(rows)
        return replaced

    @transactional
    def get_price_bars(
        self,
        session: Session,
        simulation_id: int | None,
        start: date,
        end: date,
    ) -> list[PriceBar]:
        """
        As linhas de preço dos ativos importados em [`start`, `end`], na versão que a partida
        vê, por ativo e data. Cada linha leva o ativo ao lado.
        """
        seen, memory = series_view(StockPriceHistory, simulation_id)
        rows = session.execute(
            select(Stock, StockPriceHistory)
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .where(
                Stock.asset_class != AssetClass.FUND.value,
                visible_to(simulation_id),
                StockPriceHistory.price_date >= start,
                StockPriceHistory.price_date <= end,
                seen,
            )
            .order_by(Stock.id, StockPriceHistory.price_date)
        ).all()
        bars = _price_bars(rows)
        if memory is None:
            return bars
        bars.extend(
            PriceBar(stock, *bar)
            for ticker, stock in _memory_stocks(session, memory, simulation_id).items()
            for bar in memory.bars_between(ticker, start, end)
        )
        return sorted(bars, key=_by_stock_and_day)

    @transactional
    def get_price_carry(
        self, session: Session, simulation_id: int | None, before: date
    ) -> list[PriceBar]:
        """A última linha de preço de cada ativo importado antes de `before`, em uma consulta com busca limitada pelo índice."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        latest = (
            select(StockPriceHistory)
            .where(
                StockPriceHistory.stock_id == Stock.id,
                StockPriceHistory.price_date < before,
                seen,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(1)
            .lateral()
        )
        price = aliased(StockPriceHistory, latest)
        rows = session.execute(
            select(Stock, price)
            .select_from(Stock)
            .join(latest, true())
            .where(
                Stock.asset_class != AssetClass.FUND.value, visible_to(simulation_id)
            )
            .order_by(Stock.id)
        ).all()
        bars = _price_bars(rows)
        if memory is None:
            return bars
        carry = {bar.stock.id: bar for bar in bars}
        for ticker, stock in _memory_stocks(session, memory, simulation_id).items():
            newest = memory.latest_before(ticker, before)
            known = carry.get(stock.id)
            if newest is not None and (
                known is None or known.price_date < newest.price_date
            ):
                carry[stock.id] = PriceBar(stock, *newest)
        return [carry[stock_id] for stock_id in sorted(carry)]

    @transactional
    def get_recent_closes(
        self,
        session: Session,
        current_date: date,
        days: int,
        simulation_id: int | None = None,
    ) -> dict[str, list[float]]:
        """Os últimos `days` fechamentos de cada ação até `current_date`, em ordem cronológica."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        # O prefixo (stock_id, price_date) do índice busca a janela por ativo,
        # sem percorrer todo o histórico para numerar as linhas de cada série.
        recent = (
            select(StockPriceHistory.price_date, StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == Stock.id,
                StockPriceHistory.price_date <= current_date,
                seen,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(days)
            .lateral()
        )
        rows = session.execute(
            select(Stock.ticker, recent.c.price_date, recent.c.close)
            .select_from(Stock)
            .outerjoin(recent, true())
            .where(visible_to(simulation_id))
            .order_by(Stock.id, recent.c.price_date)
        ).all()
        closes: dict[str, list[tuple[date, float]]] = {}
        for ticker, price_date, close in rows:
            values = closes.setdefault(ticker, [])
            if close is not None:
                values.append((price_date, close))
        if memory is not None:
            # O futuro entra na janela de cada ativo; vale o que há de mais recente
            for ticker, values in closes.items():
                values.extend(
                    (bar.price_date, bar.close)
                    for bar in memory.last_up_to(ticker, current_date, days)
                )
                values.sort(key=itemgetter(0))
                del values[: max(len(values) - days, 0)]
        return {
            ticker: [close for _, close in values] for ticker, values in closes.items()
        }

    @transactional
    def get_price_frame(
        self,
        session: Session,
        tickers: list[str],
        until: date,
        simulation_id: int | None = None,
    ) -> dict[str, pd.DataFrame]:
        """
        O histórico OHLCV de cada ticker até `until`, como tabela indexada pela data.

        O banco guarda o futuro gerado da partida: quem lê corta no dia corrente.
        """
        seen, memory = series_view(StockPriceHistory, simulation_id)
        rows = session.execute(
            select(
                Stock.ticker,
                StockPriceHistory.price_date,
                StockPriceHistory.open,
                StockPriceHistory.high,
                StockPriceHistory.low,
                StockPriceHistory.close,
                StockPriceHistory.volume,
            )
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .where(
                Stock.ticker.in_(tickers),
                visible_to(simulation_id),
                StockPriceHistory.price_date <= until,
                seen,
            )
            .order_by(Stock.ticker, StockPriceHistory.price_date)
        ).all()
        columns = ["open", "high", "low", "close", "volume"]
        frames: dict[str, pd.DataFrame] = {}
        for ticker in tickers:
            own = [tuple(r[1:]) for r in rows if r[0] == ticker]
            if memory is not None:
                own.extend(memory.bars_until(ticker, until))
                own.sort(key=itemgetter(0))
            frames[ticker] = pd.DataFrame(
                [r[1:] for r in own],
                columns=columns,
                index=pd.DatetimeIndex([r[0] for r in own]),
            )
        return frames

    @transactional
    def get_most_traded(
        self,
        session: Session,
        until: date,
        sessions: int,
        limit: int,
        simulation_id: int | None = None,
    ) -> list[str]:
        """
        Os `limit` tickers de maior volume financeiro médio (fechamento x volume)
        nos últimos `sessions` pregões até `until`.
        """
        seen, memory = series_view(StockPriceHistory, simulation_id)
        recent = (
            select(
                StockPriceHistory.price_date,
                StockPriceHistory.close,
                StockPriceHistory.volume,
            )
            .where(
                StockPriceHistory.stock_id == Stock.id,
                StockPriceHistory.price_date <= until,
                seen,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(sessions)
            .lateral()
        )
        if memory is not None:
            return self._most_traded_in_memory(
                session, memory, recent, until, sessions, limit, simulation_id
            )
        traded = func.avg(recent.c.close * recent.c.volume).label("traded")
        return list(
            session.scalars(
                select(Stock.ticker)
                .select_from(Stock)
                .join(recent, true())
                .where(visible_to(simulation_id))
                .group_by(Stock.id, Stock.ticker)
                .order_by(traded.desc(), Stock.ticker)
                .limit(limit)
            )
        )

    @staticmethod
    def _most_traded_in_memory(
        session: Session,
        memory: MemoryFuture,
        recent,
        until: date,
        sessions: int,
        limit: int,
        simulation_id: int | None,
    ) -> list[str]:
        """O `get_most_traded` com o futuro da memória: a janela de cada ativo junta o banco e a memória."""
        rows = session.execute(
            select(Stock.ticker, recent.c.price_date, recent.c.close, recent.c.volume)
            .select_from(Stock)
            .join(recent, true())
            .where(visible_to(simulation_id))
        ).all()
        windows: dict[str, list[tuple[date, float, int]]] = defaultdict(list)
        for ticker, price_date, close, volume in rows:
            windows[ticker].append((price_date, close, volume))
        for ticker in memory.bars:
            windows[ticker].extend(
                (bar.price_date, bar.close, bar.volume)
                for bar in memory.last_up_to(ticker, until, sessions)
            )
        traded: dict[str, float] = {}
        for ticker, window in windows.items():
            window.sort(key=itemgetter(0), reverse=True)
            latest = window[:sessions]
            if not latest:
                continue
            traded[ticker] = sum(close * volume for _, close, volume in latest) / len(
                latest
            )
        ranked = sorted(traded, key=lambda ticker: (-traded[ticker], ticker))
        return ranked[:limit]

    @transactional
    def get_stock_details(
        self,
        session: Session,
        ticker: str,
        current_date: date,
        simulation_id: int | None = None,
    ) -> StockDetailsDTO | None:
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, visible_to(simulation_id))
        ).scalar_one_or_none()
        if not stock:
            return None

        # Histórico até a data atual
        seen, memory = series_view(StockPriceHistory, simulation_id)
        history = [
            StockPriceHistoryDTO.from_model(row)
            for row in session.execute(
                select(StockPriceHistory)
                .where(
                    StockPriceHistory.stock_id == stock.id,
                    StockPriceHistory.price_date <= current_date,
                    seen,
                )
                .order_by(StockPriceHistory.price_date)
            ).scalars()
        ]
        if memory is not None and memory.stock_ids.get(ticker) == stock.id:
            history.extend(
                StockPriceHistoryDTO(**bar._asdict())
                for bar in memory.bars_until(ticker, current_date)
            )
            history.sort(key=lambda row: row.price_date)

        # Último preço do dia atual
        ph_today = (
            history[-1]
            if history
            else StockPriceHistoryDTO(
                open=0, close=0, high=0, low=0, volume=0, price_date=current_date
            )
        )
        candle = CandleDTO.from_prices(stock, ph_today)

        return StockDetailsDTO(
            **candle.model_dump(),
            history=history,
            fund_id=None,
        )

    @transactional
    def get_average_volume(
        self,
        session: Session,
        ticker: str,
        until: date,
        window: int,
        simulation_id: int | None = None,
    ) -> float:
        """Média do volume dos últimos `window` pregões até `until` (inclusive)."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        recent = (
            select(StockPriceHistory.price_date, StockPriceHistory.volume)
            .join(Stock, Stock.id == StockPriceHistory.stock_id)
            .where(
                Stock.ticker == ticker,
                visible_to(simulation_id),
                StockPriceHistory.price_date <= until,
                seen,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(window)
            .subquery()
        )
        if memory is not None:
            stored = session.execute(select(recent.c.price_date, recent.c.volume)).all()
            volumes = sorted(
                [
                    *stored,
                    *(
                        (bar.price_date, bar.volume)
                        for bar in memory.bars_until(ticker, until)
                    ),
                ],
                key=itemgetter(0),
            )[-window:]
            return (
                sum(volume for _, volume in volumes) / len(volumes) if volumes else 0.0
            )
        average = session.execute(select(func.avg(recent.c.volume))).scalar_one()
        return float(average) if average is not None else 0.0

    @transactional
    def get_average_volumes(
        self,
        session: Session,
        ticker: str,
        days: list[date],
        window: int,
        simulation_id: int | None = None,
    ) -> dict[date, float]:
        """A `get_average_volume` de cada um dos `days`, lendo o histórico uma vez."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        series = (Stock.ticker == ticker, visible_to(simulation_id), seen)
        # O pregão mais antigo que entra na média do primeiro dia
        floor = (
            select(StockPriceHistory.price_date)
            .join(Stock, Stock.id == StockPriceHistory.stock_id)
            .where(*series, StockPriceHistory.price_date <= min(days))
            .order_by(StockPriceHistory.price_date.desc())
            .offset(window - 1)
            .limit(1)
            .scalar_subquery()
        )
        rows = session.execute(
            select(StockPriceHistory.price_date, StockPriceHistory.volume)
            .join(Stock, Stock.id == StockPriceHistory.stock_id)
            .where(
                *series,
                StockPriceHistory.price_date <= max(days),
                or_(floor.is_(None), StockPriceHistory.price_date >= floor),
            )
            .order_by(StockPriceHistory.price_date)
        ).all()
        if memory is not None:
            rows = sorted(
                [
                    *rows,
                    *(
                        (bar.price_date, bar.volume)
                        for bar in memory.bars_until(ticker, max(days))
                    ),
                ],
                key=itemgetter(0),
            )
        dates = [price_date for price_date, _ in rows]
        averages: dict[date, float] = {}
        for day in days:
            end = bisect_right(dates, day)
            recent = [volume for _, volume in rows[max(end - window, 0) : end]]
            averages[day] = sum(recent) / len(recent) if recent else 0.0
        return averages

    @transactional
    def get_by_ticker(
        self, session: Session, ticker: str, simulation_id: int | None = None
    ) -> StockDTO | None:
        """O ativo do código: no catálogo, ou no catálogo e na partida quando `simulation_id` vem."""
        scope = catalog_only() if simulation_id is None else visible_in(simulation_id)
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, scope)
        ).scalar_one_or_none()
        return StockDTO.from_model(stock) if stock else None

    @transactional
    def get_by_id(self, session: Session, stock_id: int) -> StockDTO | None:
        stock = session.get(Stock, stock_id)
        return StockDTO.from_model(stock) if stock else None

    @transactional
    def get_asset_classes(
        self, session: Session, simulation_id: int
    ) -> dict[str, AssetClass]:
        """A classe de cada ativo da partida: o catálogo e as cotas de gestora dela."""
        rows = session.execute(
            select(Stock.ticker, Stock.asset_class).where(visible_in(simulation_id))
        ).all()
        return {ticker: AssetClass(value) for ticker, value in rows}

    @transactional
    def set_asset_class(
        self, session: Session, ticker: str, asset_class: AssetClass
    ) -> StockDTO | None:
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        if not stock:
            return None
        stock.asset_class = asset_class.value
        return StockDTO.from_model(stock)

    @transactional
    def get_origins(self, session: Session) -> dict[str, AssetOrigin]:
        rows = session.execute(
            select(Stock.ticker, Stock.origin).where(catalog_only())
        ).all()
        return {ticker: AssetOrigin(origin) for ticker, origin in rows}

    @transactional
    def set_origin(
        self, session: Session, ticker: str, origin: AssetOrigin
    ) -> StockDTO | None:
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        if not stock:
            return None
        stock.origin = origin.value
        return StockDTO.from_model(stock)

    @transactional
    def get_last_stock_price_history(
        self, session: Session, stock_id: int
    ) -> StockPriceHistoryDTO | None:
        price_history = (
            session.execute(
                select(StockPriceHistory)
                .where(
                    StockPriceHistory.stock_id == stock_id,
                    StockPriceHistory.simulation_id.is_(None),
                    StockPriceHistory.origin == DataOrigin.REAL.value,
                )
                .order_by(StockPriceHistory.price_date.desc())
                .limit(1)
            )
            .scalars()
            .first()
        )
        return StockPriceHistoryDTO.from_model(price_history) if price_history else None

    @transactional
    def get_real_history(
        self, session: Session, stock_id: int
    ) -> list[StockPriceHistoryDTO]:
        """Todos os pregões reais da série comum, do mais antigo ao mais novo."""
        rows = (
            session.execute(
                select(StockPriceHistory)
                .where(
                    StockPriceHistory.stock_id == stock_id,
                    StockPriceHistory.simulation_id.is_(None),
                    StockPriceHistory.origin == DataOrigin.REAL.value,
                )
                .order_by(StockPriceHistory.price_date)
            )
            .scalars()
            .all()
        )
        return [StockPriceHistoryDTO.from_model(row) for row in rows]

    @transactional
    def save_price_corrections(
        self, session: Session, stock_id: int, rows: list[StockPriceHistoryDTO]
    ) -> None:
        """Troca o preço dos pregões reais de `rows` pelo corrigido e os marca."""
        if not rows:
            return
        # Uma instrução, executada por linha em lote: o filtro pelo real fica no WHERE
        session.connection().execute(
            update(StockPriceHistory)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id.is_(None),
                StockPriceHistory.origin == DataOrigin.REAL.value,
                StockPriceHistory.price_date == bindparam("day"),
            )
            .values(
                open=bindparam("new_open"),
                high=bindparam("new_high"),
                low=bindparam("new_low"),
                close=bindparam("new_close"),
                volume=bindparam("new_volume"),
                price_corrected=True,
            ),
            [
                {
                    "day": row.price_date,
                    "new_open": row.open,
                    "new_high": row.high,
                    "new_low": row.low,
                    "new_close": row.close,
                    "new_volume": row.volume,
                }
                for row in rows
            ],
        )

    @transactional
    def get_coverage(self, session: Session) -> list[OriginCoverageDTO]:
        rows = session.execute(
            select(
                Stock.ticker,
                StockPriceHistory.origin,
                func.min(StockPriceHistory.price_date),
                func.max(StockPriceHistory.price_date),
                func.count().filter(StockPriceHistory.price_corrected),
            )
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .where(StockPriceHistory.simulation_id.is_(None), catalog_only())
            .group_by(Stock.ticker, StockPriceHistory.origin)
        ).all()
        return [
            OriginCoverageDTO(
                key=ticker,
                origin=DataOrigin(origin),
                start=start,
                end=end,
                corrected_days=corrected_days,
            )
            for ticker, origin, start, end, corrected_days in rows
        ]

    @transactional
    def get_stocks(self, session: Session) -> list[StockDTO]:
        """Os ativos importados, inclusive os que ainda não têm preço, em ordem de ticker.

        A cota de gestora e a ação de estatal fundada nascem na partida e vêm dos livros
        delas, não daqui.
        """
        stocks = (
            session.execute(
                select(Stock)
                .where(Stock.asset_class != AssetClass.FUND.value, catalog_only())
                .order_by(Stock.ticker)
            )
            .scalars()
            .all()
        )
        return [StockDTO.from_model(stock) for stock in stocks]

    @transactional
    def get_ticker_profile(
        self, session: Session, ticker: str
    ) -> TickerProfileDTO | None:
        """O perfil guardado do código, ou None quando o yfinance ainda não foi consultado."""
        profile = session.get(TickerProfile, ticker)
        return TickerProfileDTO.from_model(profile) if profile else None

    @transactional
    def save_ticker_profile(self, session: Session, profile: TickerProfileDTO) -> None:
        """Grava (ou troca) o perfil do código; o perfil vazio também vale, para o ativo
        que o yfinance devolve sem dado não ser consultado de novo."""
        values = profile.model_dump()
        session.execute(
            insert(TickerProfile)
            .values(**values)
            .on_conflict_do_update(
                index_elements=[TickerProfile.ticker],
                set_={**values, "fetched_at": func.now()},
            )
        )

    @transactional
    def classify(
        self, session: Session, ticker: str, segment: StockSegmentDTO | None
    ) -> StockDTO | None:
        """
        Põe a ação no setor e segmento informados, criando-os pelo nome quando
        ainda não existem; None tira a classificação. Setor e segmento sem
        nenhuma ação saem junto, então a lista de sugestões só tem o que está em uso.
        """
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        if not stock:
            return None

        stock.segment_id = (
            self._get_or_create_segment(session, segment).id if segment else None
        )
        session.flush()
        self._drop_orphan_segments(session)
        return StockDTO.from_model(stock)

    @transactional
    def count_simulations_trading(self, session: Session, ticker: str) -> int:
        """Quantas partidas citam o código; cada uma guarda eventos, ordens, desenhos, manchetes ou recomendações que apontam para a ação."""
        stock_id = select(Stock.id).where(Stock.ticker == ticker, catalog_only())
        citing = union(
            select(EventEquity.simulation_id).where(EventEquity.stock_id.in_(stock_id)),
            select(EventDerivative.simulation_id).where(
                EventDerivative.stock_id.in_(stock_id)
            ),
            select(StrategyLog.simulation_id).where(StrategyLog.stock_id.in_(stock_id)),
            select(ChartDrawings.simulation_id).where(
                ChartDrawings.stock_id.in_(stock_id)
            ),
            select(HouseRecommendations.simulation_id).where(
                HouseRecommendations.stock_id.in_(stock_id)
            ),
            select(News.simulation_id)
            .join(NewsStocks, NewsStocks.news_id == News.id)
            .where(NewsStocks.stock_id.in_(stock_id)),
        )
        return session.execute(
            select(func.count()).select_from(citing.subquery())
        ).scalar_one()

    @transactional
    def delete(self, session: Session, ticker: str) -> bool:
        """
        Apaga a ação com o histórico de todas as versões (a comum e as cópias congeladas
        das partidas) e o perfil; setor e segmento sem nenhuma ação saem junto.
        False quando o código não existe.
        """
        stock = session.execute(
            select(Stock).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        if not stock:
            return False

        session.execute(
            delete(StockPriceHistory).where(StockPriceHistory.stock_id == stock.id)
        )
        session.execute(
            delete(StockCorporateEvent).where(StockCorporateEvent.stock_id == stock.id)
        )
        session.execute(delete(TickerProfile).where(TickerProfile.ticker == ticker))
        session.delete(stock)
        session.flush()
        self._drop_orphan_segments(session)
        return True

    def _drop_orphan_segments(self, session: Session) -> None:
        session.execute(
            delete(Segments).where(
                ~select(Stock.id).where(Stock.segment_id == Segments.id).exists()
            )
        )
        session.execute(
            delete(Sectors).where(
                ~select(Segments.id).where(Segments.sector_id == Sectors.id).exists()
            )
        )

    def _get_or_create_segment(
        self, session: Session, segment: StockSegmentDTO
    ) -> Segments:
        sector = session.execute(
            select(Sectors).where(Sectors.name == segment.sector)
        ).scalar_one_or_none()
        if not sector:
            sector = Sectors(name=segment.sector)
            session.add(sector)
            session.flush()

        row = session.execute(
            select(Segments).where(
                Segments.sector_id == sector.id, Segments.name == segment.segment
            )
        ).scalar_one_or_none()
        if not row:
            row = Segments(sector_id=sector.id, name=segment.segment)
            session.add(row)
            session.flush()
        return row

    @transactional
    def get_classification(self, session: Session) -> dict[str, StockSegmentDTO]:
        """Setor e segmento de cada ação classificada, pelo ticker."""
        rows = session.execute(
            select(Stock.ticker, Sectors.name, Segments.name)
            .join(Segments, Segments.id == Stock.segment_id)
            .join(Sectors, Sectors.id == Segments.sector_id)
            .where(catalog_only())
        ).all()
        return {
            ticker: StockSegmentDTO(sector=sector, segment=segment)
            for ticker, sector, segment in rows
        }

    @transactional
    def get_sectors(self, session: Session) -> list[SectorDTO]:
        sectors = (
            session.execute(
                select(Sectors)
                .options(selectinload(Sectors.segments))
                .order_by(Sectors.name)
            )
            .scalars()
            .all()
        )
        return [
            SectorDTO(
                name=sector.name,
                segments=sorted(segment.name for segment in sector.segments),
            )
            for sector in sectors
        ]

    @transactional
    def get_closes_between(
        self,
        session: Session,
        tickers: list[str],
        start: date,
        end: date,
        simulation_id: int | None = None,
    ) -> dict[str, dict[date, float]]:
        """Fechamentos de cada ticker em [start, end], por dia de pregão."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        rows = session.execute(
            select(Stock.ticker, StockPriceHistory.price_date, StockPriceHistory.close)
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .where(
                Stock.ticker.in_(tickers),
                visible_to(simulation_id),
                StockPriceHistory.price_date.between(start, end),
                seen,
            )
        ).all()
        closes: dict[str, dict[date, float]] = {ticker: {} for ticker in tickers}
        for ticker, price_date, close in rows:
            closes[ticker][price_date] = close
        if memory is not None:
            for ticker in tickers:
                for bar in memory.bars_between(ticker, start, end):
                    closes[ticker][bar.price_date] = bar.close
        return closes

    @transactional
    def get_highs_lows_between(
        self,
        session: Session,
        tickers: list[str],
        start: date,
        end: date,
        simulation_id: int | None = None,
    ) -> dict[str, list[tuple[date, Decimal, Decimal]]]:
        """A máxima e a mínima de cada ticker em [start, end], por dia de pregão, em ordem cronológica; lê o futuro guardado da partida."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        rows = session.execute(
            select(
                Stock.ticker,
                StockPriceHistory.price_date,
                StockPriceHistory.high,
                StockPriceHistory.low,
            )
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .where(
                Stock.ticker.in_(tickers),
                visible_to(simulation_id),
                StockPriceHistory.price_date.between(start, end),
                seen,
            )
            .order_by(Stock.ticker, StockPriceHistory.price_date)
        ).all()
        ranges: dict[str, list[tuple[date, Decimal, Decimal]]] = {
            ticker: [] for ticker in tickers
        }
        for ticker, price_date, high, low in rows:
            ranges[ticker].append((price_date, Decimal(str(high)), Decimal(str(low))))
        if memory is not None:
            for ticker in tickers:
                ranges[ticker].extend(
                    (bar.price_date, Decimal(str(bar.high)), Decimal(str(bar.low)))
                    for bar in memory.bars_between(ticker, start, end)
                )
                ranges[ticker].sort(key=itemgetter(0))
        return ranges

    @transactional
    def get_closes_on(
        self, session: Session, on: date, simulation_id: int | None = None
    ) -> dict[str, float]:
        """Último fechamento histórico de cada ação até `on` (inclusive)."""
        seen, memory = series_view(StockPriceHistory, simulation_id)
        last = (
            select(
                StockPriceHistory.stock_id,
                func.max(StockPriceHistory.price_date).label("price_date"),
            )
            .where(StockPriceHistory.price_date <= on, seen)
            .group_by(StockPriceHistory.stock_id)
            .subquery()
        )
        rows = session.execute(
            select(Stock.ticker, StockPriceHistory.price_date, StockPriceHistory.close)
            .join(StockPriceHistory, StockPriceHistory.stock_id == Stock.id)
            .join(
                last,
                (last.c.stock_id == StockPriceHistory.stock_id)
                & (last.c.price_date == StockPriceHistory.price_date),
            )
            .where(seen, visible_to(simulation_id))
        ).all()
        closes = {ticker: (price_date, close) for ticker, price_date, close in rows}
        if memory is not None:
            for ticker in memory.bars:
                for bar in memory.last_up_to(ticker, on, 1):
                    known = closes.get(ticker)
                    if known is None or known[0] < bar.price_date:
                        closes[ticker] = (bar.price_date, bar.close)
        return {ticker: close for ticker, (_, close) in closes.items()}
