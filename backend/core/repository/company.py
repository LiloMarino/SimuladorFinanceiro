"""A persistência do que é só da empresa: o plano e o estado, as fábricas, o fechamento dos
meses, o mercado que elas disputam e as assembleias dela."""

import uuid
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.company import (
    CompanyDTO,
    CompanyFactoryRecordDTO,
    CompanyMarketDTO,
    CompanyMonthRecordDTO,
    CompanyPlanDTO,
    CompanyStateDTO,
    SupplyContractRecordDTO,
)
from backend.core.dto.stock import StockDTO
from backend.core.dto.venture import VentureAssemblyDTO
from backend.core.enum import (
    CompanySalesLimit,
    CompanySector,
    PlayerKind,
    SupplyContractStatus,
)
from backend.core.models.models import (
    Companies,
    CompanyFactories,
    CompanyMarkets,
    CompanyMonths,
    SupplyContracts,
    VentureAssemblies,
)
from backend.core.money import CENT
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


def _columns(row: Companies) -> dict:
    """Os campos da empresa que moram na linha de `companies`."""
    return {
        "sector": CompanySector(row.sector),
        "plan": CompanyPlanDTO.model_validate(row.plan),
        "next_plan": None
        if row.next_plan is None
        else CompanyPlanDTO.model_validate(row.next_plan),
        "state": CompanyStateDTO.model_validate(row.state),
    }


def _values(company: CompanyDTO) -> dict:
    return {
        "id": company.id,
        "plan": company.plan.model_dump(mode="json"),
        "next_plan": None
        if company.next_plan is None
        else company.next_plan.model_dump(mode="json"),
        "state": company.state.model_dump(mode="json"),
    }


def _contract(row: SupplyContracts) -> SupplyContractRecordDTO:
    return SupplyContractRecordDTO(
        contract_id=row.id,
        supplier_id=row.supplier_id,
        buyer_id=row.buyer_id,
        proposed_by_id=row.proposed_by_id,
        price=row.price.quantize(CENT),
        units_per_month=int(row.units_per_month),
        status=SupplyContractStatus(row.status),
        proposed_on=row.proposed_on,
        starts_on=row.starts_on,
        ends_on=row.ends_on,
        closed_on=row.closed_on,
    )


class CompanyRepository:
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
        sector: CompanySector,
        plan: CompanyPlanDTO,
        state: CompanyStateDTO,
    ) -> CompanyDTO:
        """Abre o jogador da empresa (sem usuário dono) e grava a empresa com zero ação."""
        venture = add_venture(
            session,
            simulation_id=simulation_id,
            kind=PlayerKind.COMPANY,
            stock=stock,
            client_id=client_id,
            founder_player_id=founder_player_id,
            manager_player_id=founder_player_id,
            manager_since=manager_since,
        )
        company = Companies(
            id=venture.id,
            simulation_id=simulation_id,
            sector=sector.value,
            plan=plan.model_dump(mode="json"),
            next_plan=None,
            state=state.model_dump(mode="json"),
        )
        session.add(company)
        session.flush()
        return CompanyDTO(
            **venture_values(venture, stock, client_id), **_columns(company)
        )

    @transactional
    def of_simulation(self, session: Session, simulation_id: int) -> list[CompanyDTO]:
        """As empresas da partida, em ordem de criação, quebradas incluídas."""
        rows = session.execute(
            select_ventures(Companies, Companies.id, simulation_id)
        ).all()
        return [
            CompanyDTO(
                **venture_values(venture, stock, client_id, offer, Decimal(sold)),
                **_columns(company),
            )
            for venture, company, stock, client_id, offer, sold in rows
        ]

    @transactional
    def save(self, session: Session, companies: Sequence[CompanyDTO]) -> None:
        """Grava o que muda nas empresas: a parte comum, os planos e o estado."""
        if companies:
            update_ventures(session, companies)
            session.execute(update(Companies), [_values(c) for c in companies])

    @transactional
    def add_factory(
        self,
        session: Session,
        company_id: int,
        *,
        opened_on: date,
        ready_on: date,
        cost: Decimal,
    ) -> CompanyFactoryRecordDTO:
        row = CompanyFactories(
            simulation_id=venture_simulation(session, company_id),
            company_id=company_id,
            opened_on=opened_on,
            ready_on=ready_on,
            cost=cost,
        )
        session.add(row)
        session.flush()
        return CompanyFactoryRecordDTO(
            factory_id=row.id,
            company_id=company_id,
            opened_on=opened_on,
            ready_on=ready_on,
            cost=cost,
        )

    @transactional
    def factories(
        self, session: Session, company_id: int
    ) -> list[CompanyFactoryRecordDTO]:
        """As fábricas abertas da empresa, da mais antiga à mais nova."""
        rows = session.execute(
            select(CompanyFactories)
            .where(
                CompanyFactories.company_id == company_id,
                CompanyFactories.closed_on.is_(None),
            )
            .order_by(CompanyFactories.id)
        ).scalars()
        return [
            CompanyFactoryRecordDTO(
                factory_id=row.id,
                company_id=row.company_id,
                opened_on=row.opened_on,
                ready_on=row.ready_on,
                cost=row.cost,
            )
            for row in rows
        ]

    @transactional
    def close_factories(
        self, session: Session, factory_ids: Sequence[int], day: date
    ) -> None:
        if factory_ids:
            session.execute(
                update(CompanyFactories)
                .where(CompanyFactories.id.in_(factory_ids))
                .values(closed_on=day)
            )

    @transactional
    def add_month(
        self, session: Session, company_id: int, record: CompanyMonthRecordDTO
    ) -> None:
        session.add(
            CompanyMonths(
                company_id=company_id,
                simulation_id=venture_simulation(session, company_id),
                sales_limit=record.limit.value,
                **record.model_dump(exclude={"limit"}),
            )
        )
        session.flush()

    @transactional
    def months(self, session: Session, company_id: int) -> list[CompanyMonthRecordDTO]:
        """Os meses fechados da empresa, do mais antigo ao mais novo."""
        rows = session.execute(
            select(CompanyMonths)
            .where(CompanyMonths.company_id == company_id)
            .order_by(CompanyMonths.month)
        ).scalars()
        columns = [
            name for name in CompanyMonthRecordDTO.model_fields if name != "limit"
        ]
        return [
            CompanyMonthRecordDTO(
                limit=CompanySalesLimit(row.sales_limit),
                **{name: getattr(row, name) for name in columns},
            )
            for row in rows
        ]

    @transactional
    def drop_months_from(self, session: Session, simulation_id: int, day: date) -> None:
        """Apaga os fechamentos de `day` em diante: o pregão refeito pela retomada fecha de novo."""
        session.execute(
            delete(CompanyMonths).where(
                CompanyMonths.simulation_id == simulation_id,
                CompanyMonths.closed_on >= day,
            )
        )

    @transactional
    def market(self, session: Session, simulation_id: int) -> CompanyMarketDTO | None:
        """O mercado das empresas da partida, ou None antes do primeiro aporte contado."""
        row = session.get(CompanyMarkets, simulation_id)
        if row is None:
            return None
        return CompanyMarketDTO(
            total=row.total,
            counted={
                int(player_id): Decimal(amount)
                for player_id, amount in row.counted.items()
            },
        )

    @transactional
    def save_market(
        self, session: Session, simulation_id: int, market: CompanyMarketDTO
    ) -> None:
        values = {
            "total": market.total,
            "counted": {
                str(player_id): str(amount)
                for player_id, amount in market.counted.items()
            },
        }
        session.execute(
            insert(CompanyMarkets)
            .values(simulation_id=simulation_id, **values)
            .on_conflict_do_update(index_elements=["simulation_id"], set_=values)
        )

    @transactional
    def add_contract(
        self,
        session: Session,
        simulation_id: int,
        *,
        supplier_id: int,
        buyer_id: int,
        proposed_by_id: int,
        price: Decimal,
        units_per_month: int,
        proposed_on: date,
    ) -> SupplyContractRecordDTO:
        """Grava uma proposta de contrato."""
        row = SupplyContracts(
            simulation_id=simulation_id,
            supplier_id=supplier_id,
            buyer_id=buyer_id,
            proposed_by_id=proposed_by_id,
            price=price,
            units_per_month=Decimal(units_per_month),
            status=SupplyContractStatus.PROPOSED.value,
            proposed_on=proposed_on,
        )
        session.add(row)
        session.flush()
        return _contract(row)

    @transactional
    def contracts(
        self, session: Session, simulation_id: int
    ) -> list[SupplyContractRecordDTO]:
        """Os contratos da partida, do mais antigo ao mais novo, encerrados incluídos."""
        rows = session.execute(
            select(SupplyContracts)
            .where(SupplyContracts.simulation_id == simulation_id)
            .order_by(SupplyContracts.id)
        ).scalars()
        return [_contract(row) for row in rows]

    @transactional
    def save_contracts(
        self, session: Session, contracts: Sequence[SupplyContractRecordDTO]
    ) -> None:
        """Grava o que muda num contrato: a situação e o prazo."""
        if contracts:
            session.execute(
                update(SupplyContracts),
                [
                    {
                        "id": contract.contract_id,
                        "status": contract.status.value,
                        "starts_on": contract.starts_on,
                        "ends_on": contract.ends_on,
                        "closed_on": contract.closed_on,
                    }
                    for contract in contracts
                ],
            )

    @transactional
    def create_assembly(
        self, session: Session, company_id: int, assembly: VentureAssemblyDTO
    ) -> VentureAssemblyDTO:
        row = add_assembly(session, company_id, assembly)
        return VentureAssemblyDTO(**assembly_values(row))

    @transactional
    def save_assembly(self, session: Session, assembly: VentureAssemblyDTO) -> None:
        update_assembly(session, assembly)

    @transactional
    def assemblies(self, session: Session, company_id: int) -> list[VentureAssemblyDTO]:
        """As assembleias da empresa, da mais antiga à mais nova."""
        rows = session.execute(
            select(VentureAssemblies)
            .where(VentureAssemblies.venture_id == company_id)
            .order_by(VentureAssemblies.id)
        ).scalars()
        return [VentureAssemblyDTO(**assembly_values(row)) for row in rows]
