"""As chaves compostas da partida: uma linha de uma partida não aponta para o jogador, a gestora ou o título de outra."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.fund import (
    FundAssemblyDTO,
)
from backend.core.dto.venture import (
    FundIssuanceDTO,
)
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    DrawingKind,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundComanagerEventKind,
    OrderAction,
    ProfessionAction,
    PropertySize,
    StateCompanyOrigin,
    StateCompanyStatus,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
)
from backend.core.models.models import (
    Base,
    ChartDrawings,
    EventCashflow,
    EventCredit,
    EventFixedIncome,
    FixedIncomeAsset,
    FundComanagerEvents,
    FundComanagers,
    FundDirectedIssuances,
    HouseRecommendations,
    Loans,
    News,
    NewsStocks,
    RealEstateProperties,
    StateCompanies,
    StateOfferReservations,
    StrategyLog,
    Summaries,
    VentureAssemblyVotes,
    VentureIssuanceRights,
    VentureOfferSales,
)
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)
NOW = datetime(2020, 1, 6, tzinfo=UTC)


@dataclass
class World:
    """Duas partidas: a Ana joga a A; a Bia, a B, onde há uma gestora, uma emissão e uma assembleia."""

    match_a: int
    match_b: int
    ana: int
    bia: int
    fund_id: int
    issuance_id: int
    assembly_id: int
    state_company_b: int
    state_company_a: int
    asset_a: int
    asset_uuid_a: uuid.UUID
    loan_a: uuid.UUID
    property_a: int
    catalog_stock: int
    news_b: int


def _fund_with(world: World, founder: int, manager: int):
    stock = repository.venture.claim_stock(
        world.match_b, "NOVA11", "Nova", AssetClass.FUND
    )
    assert stock is not None
    return repository.fund.create(
        simulation_id=world.match_b,
        stock=stock,
        client_id=uuid.uuid4(),
        founder_player_id=founder,
        manager_player_id=manager,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )


@pytest.fixture
def world(database: Engine) -> World:
    ana_user = repository.user.create_user(client("Ana"), "Ana")
    bia_user = repository.user.create_user(client("Bia"), "Bia")
    match_a = repository.simulation.create_simulation(simulation_settings())
    match_b = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra partida"})
    )
    ana = open_players(match_a, [ana_user.id])[ana_user.id]
    bia = open_players(match_b, [bia_user.id])[bia_user.id]
    stock = repository.stock.add_stock("ESTA3", "Estatal", AssetClass.STOCK)
    fund_stock = repository.venture.claim_stock(
        match_b, "BASE11", "Base", AssetClass.FUND
    )
    assert fund_stock is not None
    fund = repository.fund.create(
        simulation_id=match_b,
        stock=fund_stock,
        client_id=uuid.uuid4(),
        founder_player_id=bia,
        manager_player_id=bia,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    issuance = repository.venture.create_issuance(
        fund.id,
        FundIssuanceDTO(
            id=0,
            announced_on=DAY,
            quotas=Decimal(100),
            price=Decimal(10),
            preference_ends_on=DAY,
            ends_on=DAY,
            sold=Decimal(0),
            closed_on=None,
            book_price=None,
        ),
        [],
    )
    assembly = repository.fund.create_assembly(
        fund.id,
        FundAssemblyDTO(
            id=0,
            agenda=FundAssemblyAgenda.REPLACE_MANAGER,
            convener_player_id=bia,
            candidate_player_id=bia,
            previous_manager_player_id=bia,
            status=FundAssemblyStatus.VOTING,
            called_on=DAY,
            started_on=DAY,
            ends_on=DAY,
            closed_on=None,
            in_favor_quotas=None,
            against_quotas=None,
            abstention_quotas=None,
        ),
    )
    with Session(database) as session:
        companies = [
            StateCompanies(
                simulation_id=sim,
                stock_id=stock.id,
                origin=StateCompanyOrigin.IMPORTED.value,
                status=StateCompanyStatus.ACTIVE.value,
                government_share=Decimal("0.51"),
                shares=1000,
            )
            for sim in (match_a, match_b)
        ]
        asset = FixedIncomeAsset(
            simulation_id=match_a,
            asset_uuid=uuid.uuid4(),
            name="CDB",
            issuer="Banco",
            investment_type="CDB",
            rate_type="CDI",
            maturity_date=date(2030, 1, 1),
            interest_rate=Decimal("1.0"),
        )
        loan = Loans(
            id=uuid.uuid4(),
            simulation_id=match_a,
            player_id=ana,
            kind="PAYROLL",
            annual_rate=Decimal("0.1"),
            term_months=12,
            contracted_on=DAY,
            principal=Decimal(1000),
        )
        house = RealEstateProperties(
            simulation_id=match_a,
            player_id=ana,
            size=PropertySize.STUDIO.value,
            name="Apto",
            base_price=Decimal(100000),
            contract_rent=Decimal(500),
            contract_start=DAY,
            status="RENTED",
        )
        news = News(
            simulation_id=match_b,
            news_date=DAY,
            news_type="PARTY_LIFE",
            headline="Manchete",
            party_abbrs=[],
        )
        session.add_all([*companies, asset, loan, house, news])
        session.commit()
        news_b = news.id
        loan_a = loan.id
        property_a = house.id
        state_company_a, state_company_b = (c.id for c in companies)
        asset_a = asset.id
        asset_uuid_a = asset.asset_uuid
    return World(
        match_a=match_a,
        match_b=match_b,
        ana=ana,
        bia=bia,
        fund_id=fund.id,
        issuance_id=issuance.id,
        assembly_id=assembly.id,
        state_company_b=state_company_b,
        state_company_a=state_company_a,
        asset_a=asset_a,
        asset_uuid_a=asset_uuid_a,
        loan_a=loan_a,
        property_a=property_a,
        catalog_stock=stock.id,
        news_b=news_b,
    )


type Row = Callable[[World], object]

# Cada linha vive na partida B e aponta, por uma só coluna, para algo da partida A
ROWS: dict[str, tuple[Row, str]] = {
    "offer_sale_buyer": (
        lambda w: VentureOfferSales(
            simulation_id=w.match_b,
            venture_id=w.fund_id,
            day=DAY,
            buyer_player_id=w.ana,
            quotas=Decimal(1),
            price=Decimal(10),
            issuance_id=w.issuance_id,
        ),
        "venture_offer_sales_buyer_player_fkey",
    ),
    "issuance_right_player": (
        lambda w: VentureIssuanceRights(
            issuance_id=w.issuance_id,
            player_id=w.ana,
            simulation_id=w.match_b,
            rights=Decimal(1),
            bought=Decimal(0),
        ),
        "venture_issuance_rights_player_fkey",
    ),
    "assembly_vote_player": (
        lambda w: VentureAssemblyVotes(
            assembly_id=w.assembly_id,
            player_id=w.ana,
            simulation_id=w.match_b,
            in_favor=True,
            voted_on=DAY,
        ),
        "venture_assembly_votes_player_fkey",
    ),
    "comanager_player": (
        lambda w: FundComanagers(
            fund_id=w.fund_id,
            player_id=w.ana,
            simulation_id=w.match_b,
            status="INVITED",
            share=Decimal("0.1"),
            invited_on=DAY,
        ),
        "fund_comanagers_player_fkey",
    ),
    "comanager_event_player": (
        lambda w: FundComanagerEvents(
            simulation_id=w.match_b,
            fund_id=w.fund_id,
            player_id=w.ana,
            kind=FundComanagerEventKind.JOINED.value,
            share=Decimal("0.1"),
            day=DAY,
        ),
        "fund_comanager_events_player_fkey",
    ),
    "directed_issuance_buyer": (
        lambda w: FundDirectedIssuances(
            simulation_id=w.match_b,
            fund_id=w.fund_id,
            buyer_player_id=w.ana,
            quotas=Decimal(1),
            offered_on=DAY,
            status="OFFERED",
        ),
        "fund_directed_issuances_buyer_player_fkey",
    ),
    "strategy_log_player": (
        lambda w: StrategyLog(
            simulation_id=w.match_b,
            player_id=w.ana,
            event_date=DAY,
            kind=StrategyLogKind.DISABLED.value,
            quantity=Decimal(0),
        ),
        "strategy_logs_player_fkey",
    ),
    "strategy_log_asset": (
        lambda w: StrategyLog(
            simulation_id=w.match_b,
            player_id=w.bia,
            event_date=DAY,
            kind=StrategyLogKind.ORDER.value,
            strategy_key=StrategyKey.FIXED_INCOME.value,
            action=StrategyAction.INVEST.value,
            status=StrategyOrderStatus.EXECUTED.value,
            asset_uuid=w.asset_uuid_a,
        ),
        "strategy_logs_asset_fkey",
    ),
    "strategy_log_loan": (
        lambda w: StrategyLog(
            simulation_id=w.match_b,
            player_id=w.bia,
            event_date=DAY,
            kind=StrategyLogKind.ORDER.value,
            strategy_key=StrategyKey.FIXED_INCOME.value,
            action=StrategyAction.TAKE_LOAN.value,
            status=StrategyOrderStatus.EXECUTED.value,
            loan_id=w.loan_a,
        ),
        "strategy_logs_loan_fkey",
    ),
    "summary_player": (
        lambda w: Summaries(
            simulation_id=w.match_b,
            player_id=w.ana,
            game_date=DAY,
            kind="YEAR_REVIEW",
            content={},
        ),
        "summaries_player_fkey",
    ),
    "chart_drawing_player": (
        lambda w: ChartDrawings(
            simulation_id=w.match_b,
            player_id=w.ana,
            stock_id=w.catalog_stock,
            kind=DrawingKind.TREND.value,
            points=[],
        ),
        "chart_drawings_player_fkey",
    ),
    "offer_reservation_player": (
        lambda w: StateOfferReservations(
            state_company_id=w.state_company_b,
            simulation_id=w.match_b,
            player_id=w.ana,
            quantity=Decimal(1),
            reserved_on=DAY,
        ),
        "state_offer_reservations_player_fkey",
    ),
    "offer_reservation_company": (
        lambda w: StateOfferReservations(
            state_company_id=w.state_company_a,
            simulation_id=w.match_b,
            player_id=w.bia,
            quantity=Decimal(1),
            reserved_on=DAY,
        ),
        "state_offer_reservations_state_company_fkey",
    ),
    "fixed_income_event_asset": (
        lambda w: EventFixedIncome(
            simulation_id=w.match_b,
            player_id=w.bia,
            asset_id=w.asset_a,
            event_type="BUY",
            amount=Decimal(1),
            tax_withheld=Decimal(0),
            event_date=DAY,
        ),
        "event_fixed_income_asset_fkey",
    ),
    "loan_player": (
        lambda w: Loans(
            id=uuid.uuid4(),
            simulation_id=w.match_b,
            player_id=w.ana,
            kind="PAYROLL",
            annual_rate=Decimal("0.1"),
            term_months=12,
            contracted_on=DAY,
            principal=Decimal(1000),
        ),
        "loans_player_fkey",
    ),
    "credit_event_loan": (
        lambda w: EventCredit(
            simulation_id=w.match_b,
            player_id=w.bia,
            loan_id=w.loan_a,
            event_type="PAYROLL_CONTRACT",
            amount=Decimal(1000),
            event_date=DAY,
        ),
        "event_credit_loan_fkey",
    ),
    "cashflow_event_property": (
        lambda w: EventCashflow(
            simulation_id=w.match_b,
            player_id=w.bia,
            event_type=CashflowEventType.PROFESSION_ACTION.value,
            profession_action=ProfessionAction.PROPERTY_RENTED.value,
            amount=Decimal(0),
            property_id=w.property_a,
            property_rent=Decimal(1),
            event_date=DAY,
        ),
        "event_cashflow_property_fkey",
    ),
}


@pytest.mark.parametrize("case", ROWS)
def test_a_row_mixing_matches_is_refused(database: Engine, world: World, case: str):
    build, constraint = ROWS[case]

    with Session(database) as session, pytest.raises(IntegrityError, match=constraint):
        session.add(build(world))
        session.commit()


@pytest.mark.parametrize(
    ("column", "constraint"),
    [
        ("founder_player_id", "ventures_founder_player_fkey"),
        ("manager_player_id", "ventures_manager_player_fkey"),
    ],
)
def test_a_fund_with_a_player_of_another_match_is_refused(
    world: World, column: str, constraint: str
):
    founder, manager = (
        (world.ana, world.bia)
        if column == "founder_player_id"
        else (world.bia, world.ana)
    )

    with pytest.raises(IntegrityError, match=constraint):
        _fund_with(world, founder, manager)


def test_a_fund_leaving_manager_of_another_match_is_refused(
    database: Engine, world: World
):
    with (
        database.begin() as connection,
        pytest.raises(IntegrityError, match="funds_leave_manager_player_fkey"),
    ):
        connection.execute(
            text(
                "UPDATE funds SET leave_manager_player_id = :ana, leave_heir_share = 0.5"
                " WHERE id = :fund"
            ),
            {"ana": world.ana, "fund": world.fund_id},
        )


def test_a_fund_with_a_quota_of_another_match_is_refused(world: World):
    quota = repository.venture.claim_stock(
        world.match_a, "ZULU11", "Zulu", AssetClass.FUND
    )
    assert quota is not None

    with pytest.raises(IntegrityError, match="ventures_stock_fkey"):
        repository.fund.create(
            simulation_id=world.match_b,
            stock=quota,
            client_id=uuid.uuid4(),
            founder_player_id=world.bia,
            manager_player_id=world.bia,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )


MISSING_STOCK = 2_000_000_000

# Cada linha cita um ativo que não existe
STOCK_CITATIONS: dict[str, tuple[Row, str]] = {
    "strategy_logs": (
        lambda w: StrategyLog(
            simulation_id=w.match_b,
            player_id=w.bia,
            event_date=DAY,
            kind=StrategyLogKind.ORDER.value,
            strategy_key=StrategyKey.FIXED_INCOME.value,
            action=StrategyAction.BUY.value,
            status=StrategyOrderStatus.EXECUTED.value,
            quantity=Decimal(1),
            stock_id=MISSING_STOCK,
        ),
        "strategy_logs_stock_id_fkey",
    ),
    "chart_drawings": (
        lambda w: ChartDrawings(
            simulation_id=w.match_b,
            player_id=w.bia,
            stock_id=MISSING_STOCK,
            kind=DrawingKind.TREND.value,
            points=[],
        ),
        "chart_drawings_stock_id_fkey",
    ),
    "house_recommendations": (
        lambda w: HouseRecommendations(
            simulation_id=w.match_b,
            report_month=DAY,
            issued_on=DAY,
            stock_id=MISSING_STOCK,
            side=OrderAction.BUY.value,
            price=Decimal(10),
            target=Decimal(11),
            deadline=DAY,
        ),
        "house_recommendations_stock_id_fkey",
    ),
    "news_stocks": (
        lambda w: NewsStocks(news_id=w.news_b, stock_id=MISSING_STOCK),
        "news_stocks_stock_id_fkey",
    ),
}


@pytest.mark.parametrize("case", STOCK_CITATIONS)
def test_a_citation_of_a_missing_stock_is_refused(
    database: Engine, world: World, case: str
):
    build, constraint = STOCK_CITATIONS[case]

    with Session(database) as session, pytest.raises(IntegrityError, match=constraint):
        session.add(build(world))
        session.commit()


def test_deleting_a_match_does_not_depend_on_the_order_of_the_cascades():
    """O Postgres apaga a partida em camadas e confere o vínculo sem cascata na camada
    seguinte à da linha apontada: quem aponta precisa sair até a mesma camada dela."""
    tables = Base.metadata.tables.values()
    layers = {"simulations": 0}
    pending = ["simulations"]
    while pending:
        parent = pending.pop(0)
        for table in tables:
            if table.name not in layers and any(
                key.ondelete == "CASCADE" and key.referred_table.name == parent
                for key in table.foreign_key_constraints
            ):
                layers[table.name] = layers[parent] + 1
                pending.append(table.name)

    late = [
        key.name
        for table in tables
        for key in table.foreign_key_constraints
        if key.referred_table.name in layers
        and key.ondelete not in ("CASCADE", "SET NULL")
        and layers.get(table.name, len(tables)) > layers[key.referred_table.name]
    ]

    assert late == []
