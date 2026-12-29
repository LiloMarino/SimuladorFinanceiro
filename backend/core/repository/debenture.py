"""A persistência das debêntures, dos créditos de calote e da nota de risco de cada mês."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import case, delete, func, select, update
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.debenture import (
    DebentureClaimRecordDTO,
    DebentureIssuanceDTO,
    StockGradeRecordDTO,
)
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import CreditGrade, DebentureKind
from backend.core.models.models import (
    DebentureClaims,
    Debentures,
    FixedIncomeAsset,
    Players,
    StockGrades,
)
from backend.core.repository.fixed_income import FixedIncomeRepository, to_asset_dto


def _before(by_day: dict[str, str] | None, day: date) -> dict[str, str]:
    """O vendido por dia gravado, só com os dias antes de `day`."""
    return {
        sold_on: value
        for sold_on, value in (by_day or {}).items()
        if date.fromisoformat(sold_on) < day
    }


class DebentureRepository:
    @transactional
    def create(
        self,
        session: Session,
        simulation_id: int,
        asset: FixedIncomeAssetDTO,
        *,
        stock_id: int | None = None,
        company_id: int | None = None,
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
            company_id=company_id,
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
            company_id=company_id,
            kind=kind,
            grade=grade,
            volume=volume,
            issued_on=issued_on,
        )

    @transactional
    def issuances(
        self, session: Session, simulation_id: int
    ) -> list[DebentureIssuanceDTO]:
        """As emissões da partida, da mais antiga à mais nova."""
        rows = session.execute(
            select(Debentures, FixedIncomeAsset)
            .join(FixedIncomeAsset, FixedIncomeAsset.id == Debentures.asset_id)
            .where(Debentures.simulation_id == simulation_id)
            .order_by(Debentures.id)
        ).all()
        return [
            DebentureIssuanceDTO(
                id=row.id,
                asset=to_asset_dto(asset),
                stock_id=row.stock_id,
                company_id=row.company_id,
                sales=row.sales or {},
                investor_sales=row.investor_sales or {},
                kind=DebentureKind(row.kind),
                grade=CreditGrade(row.grade),
                volume=row.volume,
                sold=row.sold,
                issued_on=row.issued_on,
                closed_on=row.closed_on,
                defaulted_on=row.defaulted_on,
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
        sales: dict[date, Decimal] | None = None,
        investor_sales: dict[date, Decimal] | None = None,
    ) -> bool:
        """
        Tira `value` do volume da emissão à venda, numa escrita só; falso quando não cabe.
        A emissão em que sobra menos que `min_amount` sai da venda em `day`. `sales` é o
        vendido por dia da empresa de jogador, já com esta venda, e `investor_sales`, a parte
        dele que os investidores de fora compraram, quando esta venda é deles.
        """
        by_day = {
            column: {d.isoformat(): str(v) for d, v in by_date.items()}
            for column, by_date in (
                ("sales", sales),
                ("investor_sales", investor_sales),
            )
            if by_date is not None
        }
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
                **by_day,
            )
            .returning(Debentures.id)
        )
        return sold.first() is not None

    @transactional
    def close_offers(self, session: Session, simulation_id: int, day: date) -> None:
        """Tira da venda, em `day`, as emissões abertas dos meses anteriores."""
        session.execute(
            update(Debentures)
            .where(
                Debentures.simulation_id == simulation_id,
                Debentures.closed_on.is_(None),
                Debentures.issued_on < day.replace(day=1),
            )
            .values(closed_on=day)
        )

    @transactional
    def mark_defaulted(
        self, session: Session, debenture_ids: Sequence[int], day: date
    ) -> None:
        session.execute(
            update(Debentures)
            .where(Debentures.id.in_(debenture_ids))
            .values(
                defaulted_on=day, closed_on=func.coalesce(Debentures.closed_on, day)
            )
        )

    @transactional
    def add_claims(
        self,
        session: Session,
        simulation_id: int,
        claims: Sequence[DebentureClaimRecordDTO],
    ) -> list[DebentureClaimRecordDTO]:
        """Grava os créditos de um calote e os devolve com o id."""
        rows = [
            DebentureClaims(
                simulation_id=simulation_id,
                **claim.model_dump(
                    exclude={
                        "id",
                        "client_id",
                        "asset_uuid",
                        "asset_id",
                        "investment_type",
                    }
                ),
            )
            for claim in claims
        ]
        session.add_all(rows)
        session.flush()
        return [
            claim.model_copy(update={"id": row.id})
            for claim, row in zip(claims, rows, strict=True)
        ]

    @transactional
    def claims(
        self, session: Session, simulation_id: int
    ) -> list[DebentureClaimRecordDTO]:
        """Os créditos de calote da partida, pagos ou não, do mais antigo ao mais novo."""
        rows = session.execute(
            select(DebentureClaims, Players.client_id, FixedIncomeAsset)
            .join(Players, Players.id == DebentureClaims.player_id)
            .join(Debentures, Debentures.id == DebentureClaims.debenture_id)
            .join(FixedIncomeAsset, FixedIncomeAsset.id == Debentures.asset_id)
            .where(DebentureClaims.simulation_id == simulation_id)
            .order_by(DebentureClaims.id)
        ).all()
        return [
            DebentureClaimRecordDTO(
                id=row.id,
                debenture_id=row.debenture_id,
                player_id=row.player_id,
                client_id=client_id,
                asset_uuid=to_asset_dto(asset).asset_uuid,
                asset_id=asset.id,
                investment_type=to_asset_dto(asset).investment_type,
                owed=row.owed,
                applied=row.applied,
                applied_since=row.applied_since,
                defaulted_on=row.defaulted_on,
                cash_offer=row.cash_offer,
                cash_offer_until=row.cash_offer_until,
                settles_on=row.settles_on,
                received=row.received,
                tax=row.tax,
                paid_on=row.paid_on,
            )
            for row, client_id, asset in rows
        ]

    @transactional
    def pay_claim(
        self,
        session: Session,
        claim_id: int,
        *,
        paid_on: date,
        received: Decimal,
        tax: Decimal,
    ) -> bool:
        """Dá o crédito por pago numa escrita só; falso quando já estava."""
        paid = session.execute(
            update(DebentureClaims)
            .where(DebentureClaims.id == claim_id, DebentureClaims.paid_on.is_(None))
            .values(paid_on=paid_on, received=received, tax=tax)
            .returning(DebentureClaims.id)
        )
        return paid.first() is not None

    @transactional
    def move_claims(
        self, session: Session, source_player_id: int, target_player_id: int
    ) -> None:
        """Leva os créditos abertos de uma conta para outra, na incorporação de gestora."""
        session.execute(
            update(DebentureClaims)
            .where(
                DebentureClaims.player_id == source_player_id,
                DebentureClaims.paid_on.is_(None),
            )
            .values(player_id=target_player_id)
        )

    @transactional
    def drop_from(self, session: Session, simulation_id: int, day: date) -> None:
        """Desfaz as emissões, os encerramentos, as notas, os calotes e os pagamentos de
        crédito de `day` em diante: o pregão refeito pela retomada os grava de novo."""
        session.execute(
            delete(DebentureClaims).where(
                DebentureClaims.simulation_id == simulation_id,
                DebentureClaims.defaulted_on >= day,
            )
        )
        session.execute(
            update(DebentureClaims)
            .where(
                DebentureClaims.simulation_id == simulation_id,
                DebentureClaims.paid_on >= day,
            )
            .values(paid_on=None, received=None, tax=None)
        )
        session.execute(
            update(Debentures)
            .where(
                Debentures.simulation_id == simulation_id,
                Debentures.defaulted_on >= day,
            )
            .values(defaulted_on=None)
        )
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
        for row in session.scalars(
            select(Debentures).where(
                Debentures.simulation_id == simulation_id,
                Debentures.sales.is_not(None),
            )
        ):
            kept = _before(row.sales, day)
            if len(kept) != len(row.sales or {}):
                row.sales = kept or None
                row.sold = sum(map(Decimal, kept.values()), Decimal(0))
            investors = _before(row.investor_sales, day)
            if len(investors) != len(row.investor_sales or {}):
                row.investor_sales = investors or None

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
    def change_grades(
        self,
        session: Session,
        simulation_id: int,
        records: Sequence[StockGradeRecordDTO],
    ) -> None:
        """Regrava a nota de meses já gravados."""
        for record in records:
            session.execute(
                update(StockGrades)
                .where(
                    StockGrades.simulation_id == simulation_id,
                    StockGrades.stock_id == record.stock_id,
                    StockGrades.month == record.month,
                )
                .values(grade=record.grade.value)
            )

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
