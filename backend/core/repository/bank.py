"""A persistência do que é só do banco: o plano e o balanço, o fechamento dos meses, o mercado
do público e as assembleias dele."""

import uuid
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.bank import (
    BankClaimDTO,
    BankDTO,
    BankIssuanceDTO,
    BankMarketDTO,
    BankMonthDTO,
    BankPlanDTO,
    BankStateDTO,
)
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.venture import VentureAssemblyDTO
from backend.core.enum import BankProduct, FixedIncomeType, PlayerKind
from backend.core.models.models import (
    BankClaims,
    BankIssuances,
    BankMarkets,
    BankMonths,
    Banks,
    FixedIncomeAsset,
    Players,
    VentureAssemblies,
)
from backend.core.repository.fixed_income import FixedIncomeRepository, to_asset_dto
from backend.core.repository.venture import (
    add_assembly,
    add_venture,
    assembly_values,
    select_ventures,
    update_assembly,
    update_ventures,
    venture_simulation,
    venture_values,
)


def _columns(row: Banks) -> dict:
    """Os campos do banco que moram na linha de `banks`."""
    return {
        "plan": BankPlanDTO.model_validate(row.plan),
        "capture_changed": row.capture_changed,
        "state": BankStateDTO.model_validate(row.state),
    }


class BankRepository:
    @transactional
    def create(
        self,
        session: Session,
        *,
        simulation_id: int,
        stock: StockDTO,
        client_id: uuid.UUID,
        founder_player_id: int,
        manager_since: date,
        plan: BankPlanDTO,
        state: BankStateDTO,
    ) -> BankDTO:
        """Abre o jogador do banco (sem usuário dono) e grava o banco com zero ação."""
        venture = add_venture(
            session,
            simulation_id=simulation_id,
            kind=PlayerKind.BANK,
            stock=stock,
            client_id=client_id,
            founder_player_id=founder_player_id,
            manager_player_id=founder_player_id,
            manager_since=manager_since,
        )
        bank = Banks(
            id=venture.id,
            simulation_id=simulation_id,
            plan=plan.model_dump(mode="json"),
            capture_changed=False,
            state=state.model_dump(mode="json"),
        )
        session.add(bank)
        session.flush()
        return BankDTO(**venture_values(venture, stock, client_id), **_columns(bank))

    @transactional
    def of_simulation(self, session: Session, simulation_id: int) -> list[BankDTO]:
        """Os bancos da partida, em ordem de criação, com a oferta de abertura de cada um."""
        rows = session.execute(select_ventures(Banks, Banks.id, simulation_id)).all()
        return [
            BankDTO(
                **venture_values(venture, stock, client_id, offer, Decimal(sold)),
                **_columns(bank),
            )
            for venture, bank, stock, client_id, offer, sold in rows
        ]

    @transactional
    def save(
        self,
        session: Session,
        banks: Sequence[BankDTO],
        issuances: Sequence[BankIssuanceDTO] = (),
    ) -> None:
        """Grava de uma vez o que muda nos bancos (a parte comum, o plano e o balanço) e o
        vendido e o encerramento das emissões."""
        if banks:
            update_ventures(session, banks)
            session.execute(
                update(Banks),
                [
                    {
                        "id": bank.id,
                        "plan": bank.plan.model_dump(mode="json"),
                        "capture_changed": bank.capture_changed,
                        "state": bank.state.model_dump(mode="json"),
                    }
                    for bank in banks
                ],
            )
        if issuances:
            session.execute(
                update(BankIssuances),
                [
                    {
                        "id": issuance.id,
                        "sold": issuance.sold,
                        "closed_on": issuance.closed_on,
                    }
                    for issuance in issuances
                ],
            )

    @transactional
    def add_issuance(
        self,
        session: Session,
        simulation_id: int,
        *,
        bank_id: int,
        product: BankProduct,
        asset: FixedIncomeAssetDTO,
        issued_on: date,
        volume: Decimal,
    ) -> BankIssuanceDTO:
        """Grava o título e a emissão dele, com nada vendido."""
        asset_id = FixedIncomeRepository().get_or_create_asset(simulation_id, asset)
        row = BankIssuances(
            simulation_id=simulation_id,
            bank_id=bank_id,
            product=product.value,
            asset_id=asset_id,
            issued_on=issued_on,
            rate=asset.interest_rate,
            volume=volume,
            sold=Decimal(0),
        )
        session.add(row)
        session.flush()
        return BankIssuanceDTO(
            id=row.id,
            bank_id=bank_id,
            product=product,
            asset=asset,
            issued_on=issued_on,
            rate=asset.interest_rate,
            volume=volume,
        )

    @transactional
    def issuances(self, session: Session, simulation_id: int) -> list[BankIssuanceDTO]:
        """As emissões de todos os bancos da partida, da mais antiga à mais nova."""
        rows = session.execute(
            select(BankIssuances, FixedIncomeAsset)
            .join(FixedIncomeAsset, FixedIncomeAsset.id == BankIssuances.asset_id)
            .where(BankIssuances.simulation_id == simulation_id)
            .order_by(BankIssuances.id)
        ).all()
        return [
            BankIssuanceDTO(
                id=row.id,
                bank_id=row.bank_id,
                product=BankProduct(row.product),
                asset=to_asset_dto(asset),
                issued_on=row.issued_on,
                rate=row.rate,
                volume=row.volume,
                sold=row.sold,
                closed_on=row.closed_on,
            )
            for row, asset in rows
        ]

    @transactional
    def sell_issuance(self, session: Session, issuance_id: int, value: Decimal) -> bool:
        """Tira `value` do volume da emissão à venda, numa escrita só; falso quando não cabe."""
        sold = session.execute(
            update(BankIssuances)
            .where(
                BankIssuances.id == issuance_id,
                BankIssuances.closed_on.is_(None),
                BankIssuances.sold + value <= BankIssuances.volume,
            )
            .values(sold=BankIssuances.sold + value)
            .returning(BankIssuances.id)
        )
        return sold.first() is not None

    @transactional
    def drop_issuances_from(
        self, session: Session, simulation_id: int, day: date
    ) -> None:
        """Desfaz as emissões abertas ou encerradas de `day` em diante: o pregão refeito pela
        retomada as abre de novo."""
        session.execute(
            delete(BankIssuances).where(
                BankIssuances.simulation_id == simulation_id,
                BankIssuances.issued_on >= day,
            )
        )
        session.execute(
            update(BankIssuances)
            .where(
                BankIssuances.simulation_id == simulation_id,
                BankIssuances.closed_on >= day,
            )
            .values(closed_on=None)
        )

    @transactional
    def add_claims(
        self, session: Session, simulation_id: int, claims: Sequence[BankClaimDTO]
    ) -> list[BankClaimDTO]:
        """Grava os valores a receber de uma quebra e os devolve com o id."""
        rows = [
            BankClaims(
                simulation_id=simulation_id,
                **claim.model_dump(
                    exclude={"id", "client_id", "asset_name", "investment_type"}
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
    def pending_claims(
        self, session: Session, simulation_id: int
    ) -> list[BankClaimDTO]:
        """Os valores a receber da partida ainda sem pagamento, do mais antigo ao mais novo."""
        rows = session.execute(
            select(BankClaims, Players.client_id, FixedIncomeAsset)
            .join(Players, Players.id == BankClaims.player_id)
            .join(FixedIncomeAsset, FixedIncomeAsset.id == BankClaims.asset_id)
            .where(
                BankClaims.simulation_id == simulation_id,
                BankClaims.paid_on.is_(None),
            )
            .order_by(BankClaims.id)
        ).all()
        return [
            BankClaimDTO(
                id=row.id,
                bank_id=row.bank_id,
                player_id=row.player_id,
                client_id=client_id,
                asset_id=row.asset_id,
                asset_name=asset.name,
                investment_type=FixedIncomeType[asset.investment_type],
                value=row.value,
                applied=row.applied,
                applied_since=row.applied_since,
                covered=row.covered,
                broken_on=row.broken_on,
                payday=row.payday,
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
        """Dá o valor a receber por pago numa escrita só; falso quando já estava."""
        paid = session.execute(
            update(BankClaims)
            .where(BankClaims.id == claim_id, BankClaims.paid_on.is_(None))
            .values(paid_on=paid_on, received=received, tax=tax)
            .returning(BankClaims.id)
        )
        return paid.first() is not None

    @transactional
    def move_claims(
        self, session: Session, source_player_id: int, target_player_id: int
    ) -> None:
        """Leva os valores a receber de uma conta para outra, na incorporação de gestora."""
        session.execute(
            update(BankClaims)
            .where(
                BankClaims.player_id == source_player_id,
                BankClaims.paid_on.is_(None),
            )
            .values(player_id=target_player_id)
        )

    @transactional
    def drop_claims_from(self, session: Session, simulation_id: int, day: date) -> None:
        """Desfaz as quebras e os pagamentos de `day` em diante: o pregão refeito pela
        retomada os refaz."""
        session.execute(
            delete(BankClaims).where(
                BankClaims.simulation_id == simulation_id,
                BankClaims.broken_on >= day,
            )
        )
        session.execute(
            update(BankClaims)
            .where(
                BankClaims.simulation_id == simulation_id,
                BankClaims.paid_on >= day,
            )
            .values(paid_on=None, received=None, tax=None)
        )

    @transactional
    def create_assembly(
        self, session: Session, bank_id: int, assembly: VentureAssemblyDTO
    ) -> VentureAssemblyDTO:
        row = add_assembly(session, bank_id, assembly)
        return VentureAssemblyDTO(**assembly_values(row))

    @transactional
    def save_assembly(self, session: Session, assembly: VentureAssemblyDTO) -> None:
        update_assembly(session, assembly)

    @transactional
    def assemblies(self, session: Session, bank_id: int) -> list[VentureAssemblyDTO]:
        """As assembleias do banco, da mais antiga à mais nova."""
        rows = session.execute(
            select(VentureAssemblies)
            .where(VentureAssemblies.venture_id == bank_id)
            .order_by(VentureAssemblies.id)
        ).scalars()
        return [VentureAssemblyDTO(**assembly_values(row)) for row in rows]

    @transactional
    def add_month(self, session: Session, bank_id: int, record: BankMonthDTO) -> None:
        session.add(
            BankMonths(
                bank_id=bank_id,
                simulation_id=venture_simulation(session, bank_id),
                **record.model_dump(),
            )
        )
        session.flush()

    @transactional
    def months(self, session: Session, bank_id: int) -> list[BankMonthDTO]:
        """Os meses fechados do banco, do mais antigo ao mais novo."""
        rows = session.execute(
            select(BankMonths)
            .where(BankMonths.bank_id == bank_id)
            .order_by(BankMonths.month)
        ).scalars()
        return [BankMonthDTO.model_validate(row, from_attributes=True) for row in rows]

    @transactional
    def drop_months_from(self, session: Session, simulation_id: int, day: date) -> None:
        """Apaga os fechamentos de `day` em diante: o pregão refeito pela retomada fecha de novo."""
        session.execute(
            delete(BankMonths).where(
                BankMonths.simulation_id == simulation_id,
                BankMonths.closed_on >= day,
            )
        )

    @transactional
    def market(self, session: Session, simulation_id: int) -> BankMarketDTO | None:
        """O mercado do público da partida, ou None antes do primeiro aporte contado."""
        row = session.get(BankMarkets, simulation_id)
        if row is None:
            return None
        return BankMarketDTO(
            total=row.total,
            counted={
                int(player_id): Decimal(amount)
                for player_id, amount in row.counted.items()
            },
        )

    @transactional
    def save_market(
        self, session: Session, simulation_id: int, market: BankMarketDTO
    ) -> None:
        values = {
            "total": market.total,
            "counted": {
                str(player_id): str(amount)
                for player_id, amount in market.counted.items()
            },
        }
        session.execute(
            insert(BankMarkets)
            .values(simulation_id=simulation_id, **values)
            .on_conflict_do_update(index_elements=["simulation_id"], set_=values)
        )
