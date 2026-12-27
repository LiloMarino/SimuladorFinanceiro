"""A persistência das debêntures das empresas da bolsa e da nota de risco de cada mês."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import case, delete, select, update
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.debenture import DebentureIssuanceDTO, StockGradeRecordDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import CreditGrade, DebentureKind
from backend.core.models.models import Debentures, FixedIncomeAsset, StockGrades
from backend.core.repository.fixed_income import FixedIncomeRepository, to_asset_dto
from backend.core.utils import required


class DebentureRepository:
    @transactional
    def create(
        self,
        session: Session,
        simulation_id: int,
        asset: FixedIncomeAssetDTO,
        *,
        stock_id: int,
        kind: DebentureKind,
        grade: CreditGrade,
        volume: Decimal,
        issued_on: date,
    ) -> DebentureIssuanceDTO:
        """Grava o título e a emissão dele, com nada vendido."""
        asset_id = FixedIncomeRepository().get_or_create_asset(simulation_id, asset)
        row = Debentures(
            simulation_id=simulation_id,
            asset_id=asset_id,
            stock_id=stock_id,
            kind=kind.value,
            grade=grade.value,
            volume=volume,
            sold=Decimal(0),
            issued_on=issued_on,
        )
        session.add(row)
        session.flush()
        return DebentureIssuanceDTO(
            id=row.id,
            asset=asset,
            stock_id=stock_id,
            kind=kind,
            grade=grade,
            volume=volume,
            issued_on=issued_on,
        )

    @transactional
    def issuances(
        self, session: Session, simulation_id: int
    ) -> list[DebentureIssuanceDTO]:
        """As emissões das empresas da bolsa na partida, da mais antiga à mais nova."""
        rows = session.execute(
            select(Debentures, FixedIncomeAsset)
            .join(FixedIncomeAsset, FixedIncomeAsset.id == Debentures.asset_id)
            .where(
                Debentures.simulation_id == simulation_id,
                Debentures.stock_id.is_not(None),
            )
            .order_by(Debentures.id)
        ).all()
        return [
            DebentureIssuanceDTO(
                id=row.id,
                asset=to_asset_dto(asset),
                stock_id=required(row.stock_id),
                kind=DebentureKind(row.kind),
                grade=CreditGrade(row.grade),
                volume=row.volume,
                sold=row.sold,
                issued_on=row.issued_on,
                closed_on=row.closed_on,
            )
            for row, asset in rows
        ]

    @transactional
    def sell(
        self,
        session: Session,
        debenture_id: int,
        value: Decimal,
        *,
        day: date,
        min_amount: Decimal,
    ) -> bool:
        """
        Tira `value` do volume da emissão à venda, numa escrita só; falso quando não cabe.
        A emissão em que sobra menos que `min_amount` sai da venda em `day`.
        """
        sold = session.execute(
            update(Debentures)
            .where(
                Debentures.id == debenture_id,
                Debentures.closed_on.is_(None),
                Debentures.sold + value <= Debentures.volume,
            )
            .values(
                sold=Debentures.sold + value,
                closed_on=case(
                    (Debentures.volume - Debentures.sold - value < min_amount, day),
                    else_=None,
                ),
            )
            .returning(Debentures.id)
        )
        return sold.first() is not None

    @transactional
    def close_offers(self, session: Session, simulation_id: int, day: date) -> None:
        """Tira da venda, em `day`, toda emissão ainda aberta."""
        session.execute(
            update(Debentures)
            .where(
                Debentures.simulation_id == simulation_id,
                Debentures.closed_on.is_(None),
            )
            .values(closed_on=day)
        )

    @transactional
    def drop_from(self, session: Session, simulation_id: int, day: date) -> None:
        """Desfaz as emissões, os encerramentos e as notas de `day` em diante: o pregão
        refeito pela retomada os grava de novo."""
        session.execute(
            delete(Debentures).where(
                Debentures.simulation_id == simulation_id,
                Debentures.issued_on >= day,
            )
        )
        session.execute(
            update(Debentures)
            .where(
                Debentures.simulation_id == simulation_id,
                Debentures.closed_on >= day,
            )
            .values(closed_on=None)
        )
        session.execute(
            delete(StockGrades).where(
                StockGrades.simulation_id == simulation_id,
                StockGrades.month >= day,
            )
        )

    @transactional
    def save_grades(
        self,
        session: Session,
        simulation_id: int,
        records: Sequence[StockGradeRecordDTO],
    ) -> None:
        session.add_all(
            StockGrades(
                simulation_id=simulation_id,
                stock_id=record.stock_id,
                month=record.month,
                grade=record.grade.value,
                volatility=record.volatility,
                drawdown=record.drawdown,
            )
            for record in records
        )
        session.flush()

    @transactional
    def grades(self, session: Session, simulation_id: int) -> list[StockGradeRecordDTO]:
        """As notas de todos os meses da partida, do mais antigo ao mais novo."""
        rows = session.scalars(
            select(StockGrades)
            .where(StockGrades.simulation_id == simulation_id)
            .order_by(StockGrades.month, StockGrades.stock_id)
        ).all()
        return [
            StockGradeRecordDTO(
                stock_id=row.stock_id,
                month=row.month,
                grade=CreditGrade(row.grade),
                volatility=row.volatility,
                drawdown=row.drawdown,
            )
            for row in rows
        ]
