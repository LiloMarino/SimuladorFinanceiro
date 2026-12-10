from datetime import UTC, date, datetime

from sqlalchemy import Select, func, insert, select
from sqlalchemy.dialects.postgresql import aggregate_order_by
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.news import NewsDTO
from backend.core.enum import NewsType
from backend.core.models.models import News, NewsStocks, Stock
from backend.core.repository.stock_scope import stock_ids, visible_in


def _with_tickers() -> Select:
    """A manchete com os tickers dos ativos que ela cita, em ordem alfabética."""
    tickers = (
        select(func.array_agg(aggregate_order_by(Stock.ticker, Stock.ticker)))
        .select_from(NewsStocks)
        .join(Stock, Stock.id == NewsStocks.stock_id)
        .where(NewsStocks.news_id == News.id)
        .scalar_subquery()
    )
    return select(News, func.coalesce(tickers, []).label("tickers"))


def _dto(row: News, tickers: list[str]) -> NewsDTO:
    return NewsDTO(
        id=row.id,
        news_date=row.news_date,
        news_type=NewsType(row.news_type),
        headline=row.headline,
        dek=row.dek,
        tickers=tickers,
        party_abbrs=row.party_abbrs,
        change_pct=None if row.change_pct is None else float(row.change_pct),
    )


class NewsRepository:
    @transactional
    def create(
        self,
        session: Session,
        simulation_id: int,
        news_date: date,
        news_type: NewsType,
        headline: str,
        dek: str | None,
        tickers: list[str],
        party_abbrs: list[str],
        change_pct: float | None = None,
    ) -> NewsDTO:
        row = session.scalars(
            insert(News)
            .values(
                simulation_id=simulation_id,
                news_date=news_date,
                news_type=news_type.value,
                headline=headline,
                dek=dek,
                party_abbrs=party_abbrs,
                change_pct=change_pct,
                created_at=datetime.now(UTC),
            )
            .returning(News)
        ).one()
        # O código que não é ativo da partida nem do catálogo fica só no texto da manchete
        ids = stock_ids(session, {(simulation_id, ticker) for ticker in tickers})
        cited = {
            ticker: ids[simulation_id, ticker]
            for ticker in tickers
            if (simulation_id, ticker) in ids
        }
        if cited:
            session.execute(
                insert(NewsStocks),
                [
                    {"news_id": row.id, "stock_id": stock_id}
                    for stock_id in cited.values()
                ],
            )
        return _dto(row, sorted(cited))

    @transactional
    def of_month(
        self, session: Session, simulation_id: int, month: date
    ) -> list[NewsDTO]:
        """As manchetes do mês de `month`, da mais nova para a mais antiga; no mesmo dia, a última publicada primeiro."""
        first = month.replace(day=1)
        following = (
            first.replace(year=first.year + 1, month=1)
            if first.month == 12
            else first.replace(month=first.month + 1)
        )
        rows = session.execute(
            _with_tickers()
            .where(
                News.simulation_id == simulation_id,
                News.news_date >= first,
                News.news_date < following,
            )
            .order_by(News.news_date.desc(), News.id.desc())
        )
        return [_dto(row, tickers) for row, tickers in rows]

    @transactional
    def of_ticker(
        self, session: Session, simulation_id: int, ticker: str
    ) -> list[NewsDTO]:
        """As manchetes que citam `ticker`, da mais antiga para a mais nova; no mesmo dia, na ordem em que foram publicadas."""
        cited = (
            select(NewsStocks.news_id)
            .join(Stock, Stock.id == NewsStocks.stock_id)
            .where(Stock.ticker == ticker, visible_in(simulation_id))
        )
        rows = session.execute(
            _with_tickers()
            .where(News.simulation_id == simulation_id, News.id.in_(cited))
            .order_by(News.news_date, News.id)
        )
        return [_dto(row, tickers) for row, tickers in rows]
