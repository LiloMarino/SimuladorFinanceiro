from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, Numeric, cast, column, func, insert, or_, select
from sqlalchemy import values as values_table
from sqlalchemy.dialects.postgresql import insert as upsert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.generated_future import FutureParamsDTO, GeneratedFutureDTO
from backend.core.dto.series_coverage import SeriesKind
from backend.core.enum import DataOrigin
from backend.core.models.models import (
    EconomicIndicatorHistory,
    GeneratedFuture,
    Stock,
    StockCorporateEvent,
    StockPriceHistory,
)
from backend.core.repository.generated_swap import (
    drop_generated,
    freeze_generated,
    played_periods,
)
from backend.core.repository.memory_future import MemoryFuture
from backend.core.repository.stock_scope import catalog_only

type PriceRow = tuple[str, date, float, float, float, float, int]
type IndicatorRow = tuple[str, date, Decimal]


@dataclass(frozen=True)
class GeneratedRows:
    """As linhas geradas de uma série, nas colunas da tabela dela, sem chave nem origem."""

    kind: SeriesKind
    key: str
    rows: list[dict]
    # Proventos do ativo (`ex_date`, `kind`, `value`), gravados com as linhas dele
    events: list[dict] = field(default_factory=list)


class GeneratedFutureRepository:
    @transactional
    def get(self, session: Session) -> GeneratedFutureDTO | None:
        future = session.get(GeneratedFuture, 1)
        if future is None:
            return None
        return GeneratedFutureDTO(
            until=future.until,
            seed=future.seed,
            temperature=float(future.temperature),
            inflation_level=float(future.inflation_level),
            surge_frequency=float(future.surge_frequency),
            surge_intensity=float(future.surge_intensity),
            generated_at=future.generated_at,
            real_advanced_until=future.real_advanced_until,
            saved_simulations_on_future=self._count_saved_on_future(session),
        )

    def _count_saved_on_future(self, session: Session) -> int:
        """Partidas salvas que já jogaram algum dia do futuro gerado comum."""
        periods = played_periods(session)
        if not periods:
            return 0
        played = (
            values_table(
                column("start", Date),
                column("end", Date),
                name="played",
            )
            .data([(start, end) for _, start, end in periods])
            .alias("played")
        )
        on_generated = [
            select(model)
            .where(
                model.simulation_id.is_(None),
                model.origin == DataOrigin.GENERATED.value,
                day.between(played.c.start, played.c.end),
            )
            .exists()
            for model, day in (
                (StockPriceHistory, StockPriceHistory.price_date),
                (EconomicIndicatorHistory, EconomicIndicatorHistory.ref_date),
            )
        ]
        return session.execute(
            select(func.count()).select_from(played).where(or_(*on_generated))
        ).scalar_one()

    @transactional
    def get_real_prices(self, session: Session) -> Sequence[PriceRow]:
        """Todos os pregões reais da série comum, por ativo e em ordem de data."""
        return session.execute(
            select(
                Stock.ticker,
                StockPriceHistory.price_date,
                StockPriceHistory.open,
                StockPriceHistory.high,
                StockPriceHistory.low,
                StockPriceHistory.close,
                StockPriceHistory.volume,
            )
            .join(Stock, Stock.id == StockPriceHistory.stock_id)
            .where(
                StockPriceHistory.simulation_id.is_(None),
                StockPriceHistory.origin == DataOrigin.REAL.value,
                catalog_only(),
            )
            .order_by(Stock.ticker, StockPriceHistory.price_date)
        ).all()

    @transactional
    def get_real_indicators(self, session: Session) -> Sequence[IndicatorRow]:
        return session.execute(
            select(
                EconomicIndicatorHistory.series,
                EconomicIndicatorHistory.ref_date,
                EconomicIndicatorHistory.value,
            )
            .where(
                EconomicIndicatorHistory.simulation_id.is_(None),
                EconomicIndicatorHistory.origin == DataOrigin.REAL.value,
            )
            .order_by(
                EconomicIndicatorHistory.series, EconomicIndicatorHistory.ref_date
            )
        ).all()

    @transactional
    def get_real_fingerprint(self, session: Session) -> tuple:
        """
        O resumo de tudo o que o gerador lê do real: muda quando um valor muda, mesmo com
        a mesma quantidade de linhas e a mesma última data.
        """
        stocks = session.execute(
            select(
                Stock.id,
                Stock.ticker,
                Stock.asset_class,
                Stock.currency,
                Stock.segment_id,
            )
            .where(catalog_only())
            .order_by(Stock.id)
        ).all()
        prices = session.execute(
            select(
                StockPriceHistory.stock_id,
                func.count(),
                func.max(StockPriceHistory.price_date),
                # A soma em `numeric` é exata: a de `double` varia com a ordem das linhas
                *(
                    func.sum(cast(price, Numeric))
                    for price in (
                        StockPriceHistory.open,
                        StockPriceHistory.high,
                        StockPriceHistory.low,
                        StockPriceHistory.close,
                    )
                ),
                func.sum(StockPriceHistory.volume),
            )
            .where(
                StockPriceHistory.simulation_id.is_(None),
                StockPriceHistory.origin == DataOrigin.REAL.value,
            )
            .group_by(StockPriceHistory.stock_id)
            .order_by(StockPriceHistory.stock_id)
        ).all()
        indicators = session.execute(
            select(
                EconomicIndicatorHistory.series,
                func.count(),
                func.max(EconomicIndicatorHistory.ref_date),
                func.sum(EconomicIndicatorHistory.value),
            )
            .where(
                EconomicIndicatorHistory.simulation_id.is_(None),
                EconomicIndicatorHistory.origin == DataOrigin.REAL.value,
            )
            .group_by(EconomicIndicatorHistory.series)
            .order_by(EconomicIndicatorHistory.series)
        ).all()
        events = session.execute(
            select(
                StockCorporateEvent.stock_id,
                func.count(),
                func.max(StockCorporateEvent.ex_date),
                func.sum(StockCorporateEvent.value),
            )
            .where(
                StockCorporateEvent.simulation_id.is_(None),
                StockCorporateEvent.origin == DataOrigin.REAL.value,
            )
            .group_by(StockCorporateEvent.stock_id)
            .order_by(StockCorporateEvent.stock_id)
        ).all()
        return (
            tuple(map(tuple, stocks)),
            tuple(map(tuple, prices)),
            tuple(map(tuple, indicators)),
            tuple(map(tuple, events)),
        )

    @staticmethod
    def _insert_series(
        session: Session,
        series: list[GeneratedRows],
        simulation_id: int | None,
        on_progress: Callable[[str, int, int], None],
    ) -> None:
        """Grava as séries geradas na versão dada: a comum (sem partida) ou a cópia de uma partida."""
        stock_ids = GeneratedFutureRepository._catalog_ids(session)
        for done, generated in enumerate(series, start=1):
            on_progress(generated.key, done, len(series))
            if not generated.rows:
                continue
            if generated.kind is SeriesKind.STOCK:
                model, key = StockPriceHistory, {"stock_id": stock_ids[generated.key]}
            else:
                model, key = EconomicIndicatorHistory, {"series": generated.key}
            session.execute(
                insert(model),
                [
                    {
                        **row,
                        **key,
                        "origin": DataOrigin.GENERATED.value,
                        "simulation_id": simulation_id,
                    }
                    for row in generated.rows
                ],
            )
            if generated.events:
                session.execute(
                    insert(StockCorporateEvent),
                    [
                        {
                            **event,
                            **key,
                            "origin": DataOrigin.GENERATED.value,
                            "simulation_id": simulation_id,
                        }
                        for event in generated.events
                    ],
                )

    @staticmethod
    def _catalog_ids(session: Session) -> dict[str, int]:
        return dict(
            session.execute(select(Stock.ticker, Stock.id).where(catalog_only())).all()
        )

    @transactional
    def in_memory(self, session: Session, series: list[GeneratedRows]) -> MemoryFuture:
        """O futuro no formato que a partida lê da memória, com as casas que as colunas do banco guardam."""
        return MemoryFuture.of(series, self._catalog_ids(session))

    @transactional
    def replace(
        self,
        session: Session,
        params: FutureParamsDTO,
        series: list[GeneratedRows],
        generated_at: datetime,
        on_progress: Callable[[str, int, int], None],
    ) -> None:
        """
        Troca o futuro comum pelo novo numa transação só: as partidas salvas
        guardam o que jogaram, o gerado antigo sai e o novo entra. `on_progress`
        roda antes de cada série e pode interromper a troca levantando exceção,
        o que desfaz tudo.
        """
        for model in (StockPriceHistory, EconomicIndicatorHistory, StockCorporateEvent):
            freeze_generated(session, model, [])
            drop_generated(session, model, [])

        self._insert_series(session, series, None, on_progress)

        values = {
            "seed": params.seed,
            "temperature": Decimal(str(params.temperature)),
            "inflation_level": Decimal(str(params.inflation_level)),
            "surge_frequency": Decimal(str(params.surge_frequency)),
            "surge_intensity": Decimal(str(params.surge_intensity)),
            "until": params.until,
            "generated_at": generated_at,
            "real_advanced_until": None,
        }
        session.execute(
            upsert(GeneratedFuture)
            .values(id=1, **values)
            .on_conflict_do_update(index_elements=["id"], set_=values)
        )
