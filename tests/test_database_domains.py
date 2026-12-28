"""Os domínios fechados do banco: o enum nativo recusa o valor de fora e cada CHECK exige a coluna exatamente nos tipos que a levam."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from functools import cached_property
from typing import Any

import pytest
from sqlalchemy import CheckConstraint, Engine, text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.exc import DataError, IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.administrator import SECTORS
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.fund import FundAssemblyDTO
from backend.core.dto.profession import (
    CONCLUDE_PREFIX,
    ENROLL_PREFIX,
    SECTOR_PREFIX,
    EnrollStep,
    SwitchSector,
)
from backend.core.dto.real_estate import PropertyDraft
from backend.core.enum import (
    AcademicStep,
    AchievementCode,
    AssetClass,
    CashflowEventType,
    CompanySector,
    CreditEventType,
    EquityEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundComanagerEventKind,
    FundComanagerStatus,
    FundRiskType,
    HouseResult,
    LifeEventKey,
    LoanKind,
    OrderAction,
    PlayerKind,
    PrepaymentMode,
    Profession,
    ProfessionAction,
    PropertySize,
    PropertyStatus,
    StateCompanyOrigin,
    StateCompanySize,
    StateCompanyStatus,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
    SupplyContractStatus,
    VentureIssuanceKind,
)
from backend.core.models.models import (
    Base,
    Companies,
    EventCashflow,
    EventCredit,
    EventEquity,
    FundAssemblyTerms,
    FundComanagerEvents,
    FundComanagers,
    HouseRecommendations,
    Loans,
    Players,
    RealEstateProperties,
    StateCompanies,
    StrategyLog,
    SupplyContracts,
    VentureAssemblies,
    VentureIssuances,
    Ventures,
)
from backend.features.achievements.catalog import CATALOG
from backend.features.strategy.registry import STRATEGIES
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)
NOW = datetime(2020, 1, 6, tzinfo=UTC)


@dataclass
class Context:
    """Uma partida com um jogador, uma ação, uma gestora, um empréstimo e um imóvel."""

    database: Engine
    simulation_id: int
    player_id: int
    stock_id: int
    fund_id: int
    loan_id: uuid.UUID

    def assembly(self, agenda: FundAssemblyAgenda) -> int:
        """Uma assembleia nova da pauta, a linha-mãe dos termos que ela leva a votação."""
        with Session(self.database) as session:
            row = VentureAssemblies(
                **_assembly(self, agenda=agenda.value, candidate_player_id=None)
            )
            session.add(row)
            session.commit()
            return row.id

    @cached_property
    def companies(self) -> tuple[int, int]:
        """Uma indústria e uma varejista, as duas pontas de um contrato de fornecimento."""
        return (
            self._company("INDU3", CompanySector.INDUSTRY),
            self._company("LOJA3", CompanySector.RETAIL),
        )

    def _company(self, ticker: str, sector: CompanySector) -> int:
        stock = repository.venture.claim_stock(
            self.simulation_id, ticker, ticker, AssetClass.COMPANY
        )
        assert stock is not None
        with Session(self.database) as session:
            player = Players(
                simulation_id=self.simulation_id,
                kind=PlayerKind.COMPANY.value,
                client_id=uuid.uuid4(),
                starting_cash=Decimal(0),
            )
            session.add(player)
            session.flush()
            session.add(
                Ventures(
                    id=player.id,
                    simulation_id=self.simulation_id,
                    kind=PlayerKind.COMPANY.value,
                    stock_id=stock.id,
                    founder_player_id=self.player_id,
                    manager_player_id=self.player_id,
                    quotas=Decimal(1000),
                )
            )
            session.flush()
            session.add(
                Companies(
                    id=player.id,
                    simulation_id=self.simulation_id,
                    sector=sector.value,
                    plan={},
                    state={},
                )
            )
            session.commit()
            return player.id


@pytest.fixture
def context(database: Engine) -> Context:
    user = repository.user.create_user(client("Ana"), "Ana")
    stock = repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = open_players(simulation_id, [user.id])[user.id]
    fund_stock = repository.venture.claim_stock(
        simulation_id, "BASE11", "Base", AssetClass.FUND
    )
    assert fund_stock is not None
    fund = repository.fund.create(
        simulation_id=simulation_id,
        stock=fund_stock,
        client_id=uuid.uuid4(),
        founder_player_id=player_id,
        manager_player_id=player_id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    loan_id = uuid.uuid4()
    with Session(database) as session:
        session.add(
            Loans(
                id=loan_id,
                simulation_id=simulation_id,
                player_id=player_id,
                kind=LoanKind.CREDIT.value,
                grade="AAA",
                annual_rate=Decimal("0.1"),
                term_months=12,
                contracted_on=DAY,
                principal=Decimal(1000),
            )
        )
        session.commit()
    return Context(database, simulation_id, player_id, stock.id, fund.id, loan_id)


# Cada grupo de domínio fechado recusa o valor que não é de nenhum membro


def _refuses_the_value(database: Engine, row: object) -> None:
    with Session(database) as session, pytest.raises(DataError, match="enum"):
        session.add(row)
        session.commit()


def test_an_event_type_outside_the_enum_is_refused(database: Engine, context: Context):
    _refuses_the_value(
        database,
        EventCashflow(
            simulation_id=context.simulation_id,
            player_id=context.player_id,
            event_type="NOT_AN_EVENT",
            amount=Decimal(1),
            event_date=DAY,
        ),
    )


def test_a_strategy_key_outside_the_enum_is_refused(database: Engine, context: Context):
    _refuses_the_value(
        database,
        StrategyLog(
            simulation_id=context.simulation_id,
            player_id=context.player_id,
            event_date=DAY,
            kind=StrategyLogKind.ENABLED.value,
            strategy_key="not_a_strategy",
            params={},
            quantity=Decimal(0),
        ),
    )


def test_a_strategy_log_refuses_the_json_null_in_params(
    database: Engine, context: Context
):
    with Session(database) as session:
        log = StrategyLog(
            simulation_id=context.simulation_id,
            player_id=context.player_id,
            event_date=DAY,
            kind=StrategyLogKind.ENABLED.value,
            strategy_key=StrategyKey.MOVING_AVERAGE_CROSS.value,
            params={},
            quantity=Decimal(0),
        )
        session.add(log)
        session.commit()
        with pytest.raises(IntegrityError, match="params_not_json_null"):
            session.execute(text("UPDATE strategy_logs SET params = 'null'::jsonb"))


def test_an_assembly_agenda_outside_the_enum_is_refused(
    database: Engine, context: Context
):
    _refuses_the_value(
        database,
        VentureAssemblies(
            **_assembly(context, agenda="NOT_AN_AGENDA"),
        ),
    )


def test_a_state_company_status_outside_the_enum_is_refused(
    database: Engine, context: Context
):
    _refuses_the_value(
        database, StateCompanies(**_state_company(context, status="GONE"))
    )


def test_a_property_status_outside_the_enum_is_refused(
    database: Engine, context: Context
):
    _refuses_the_value(
        database, RealEstateProperties(**_property(context, status="GONE"))
    )


def test_a_player_color_outside_the_palette_is_refused(
    database: Engine, context: Context
):
    _refuses_the_value(
        database,
        Players(
            simulation_id=context.simulation_id,
            kind="BOT",
            nickname="Bot",
            client_id=uuid.uuid4(),
            color="chart-99",
            starting_cash=Decimal(0),
        ),
    )


# As linhas válidas de cada tabela; cada caso troca só as colunas que a regra mexe


def _cashflow(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "event_type": CashflowEventType.CAPITAL_INCOME.value,
        "amount": Decimal(1),
        "event_date": DAY,
        **columns,
    }


def _credit(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "loan_id": c.loan_id,
        "event_type": CreditEventType.CONTRACT.value,
        "amount": Decimal(1),
        "event_date": DAY,
        **columns,
    }


def _assembly(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "venture_id": c.fund_id,
        "convener_player_id": c.player_id,
        "candidate_player_id": c.player_id,
        "previous_manager_player_id": c.player_id,
        "agenda": FundAssemblyAgenda.REPLACE_MANAGER.value,
        "status": FundAssemblyStatus.VOTING.value,
        "called_on": DAY,
        "ends_on": DAY,
        **columns,
    }


def _issuance(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "venture_id": c.fund_id,
        "kind": VentureIssuanceKind.FOLLOW_ON.value,
        "announced_on": DAY,
        "quotas": Decimal(10),
        "price": Decimal(100),
        "preference_ends_on": DAY,
        "ends_on": DAY,
        "book_price": Decimal(110),
        **columns,
    }


def _opening(c: Context, **columns: Any) -> dict[str, Any]:
    return _issuance(
        c,
        **{
            "kind": VentureIssuanceKind.OPENING.value,
            "preference_ends_on": None,
            "book_price": None,
            **columns,
        },
    )


def _supply_contract(c: Context, **columns: Any) -> dict[str, Any]:
    supplier_id, buyer_id = c.companies
    return {
        "simulation_id": c.simulation_id,
        "supplier_id": supplier_id,
        "buyer_id": buyer_id,
        "proposed_by_id": supplier_id,
        "price": Decimal(40),
        "units_per_month": Decimal(100),
        "status": SupplyContractStatus.PROPOSED.value,
        "proposed_on": DAY,
        **columns,
    }


def _terms(c: Context, agenda: FundAssemblyAgenda, **columns: Any) -> dict[str, Any]:
    return {
        "assembly_id": c.assembly(agenda),
        "simulation_id": c.simulation_id,
        "agenda": agenda.value,
        **columns,
    }


def _fee_terms(c: Context, **columns: Any) -> dict[str, Any]:
    return _terms(
        c,
        FundAssemblyAgenda.FEE_INCREASE,
        **{
            "previous_management_fee": Decimal("0.02"),
            "previous_performance_fee": Decimal("0.2"),
            "proposed_management_fee": Decimal("0.03"),
            "proposed_performance_fee": Decimal("0.25"),
            **columns,
        },
    )


def _risk_terms(c: Context, **columns: Any) -> dict[str, Any]:
    return _terms(
        c,
        FundAssemblyAgenda.RISK_TYPE_CHANGE,
        **{
            "previous_risk_type": FundRiskType.CONSERVATIVE.value,
            "proposed_risk_type": FundRiskType.STOCK.value,
            **columns,
        },
    )


def _merge_terms(c: Context, **columns: Any) -> dict[str, Any]:
    return _terms(
        c, FundAssemblyAgenda.MERGE, **{"partner_fund_id": c.fund_id, **columns}
    )


def _comanager_event(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "fund_id": c.fund_id,
        "player_id": c.player_id,
        "kind": FundComanagerEventKind.JOINED.value,
        "share": Decimal("0.1"),
        "day": DAY,
        **columns,
    }


def _equity(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "event_date": DAY,
        "stock_id": c.stock_id,
        "event_type": EquityEventType.SPLIT.value,
        "quantity": Decimal(-5),
        "price": Decimal(0),
        "impact_factor": Decimal(1),
        **columns,
    }


def _comanager(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "fund_id": c.fund_id,
        "player_id": c.player_id,
        "status": FundComanagerStatus.ACTIVE.value,
        "share": Decimal("0.2"),
        "invited_on": DAY,
        "since": DAY,
        **columns,
    }


def _recommendation(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "report_month": DAY,
        "issued_on": DAY,
        "stock_id": c.stock_id,
        "side": OrderAction.BUY.value,
        "price": Decimal(10),
        "target": Decimal(11),
        "deadline": DAY,
        **columns,
    }


def _loan(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "id": uuid.uuid4(),
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "kind": LoanKind.PAYROLL.value,
        "annual_rate": Decimal("0.1"),
        "term_months": 12,
        "contracted_on": DAY,
        "principal": Decimal(1000),
        **columns,
    }


def _property(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "size": PropertySize.STUDIO.value,
        "name": "Apto",
        "base_price": Decimal(100000),
        "contract_rent": Decimal(500),
        "contract_start": DAY,
        "status": PropertyStatus.RENTED.value,
        **columns,
    }


def _state_company(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "stock_id": c.stock_id,
        "origin": StateCompanyOrigin.IMPORTED.value,
        "government_share": Decimal("0.51"),
        "shares": 1000,
        "status": StateCompanyStatus.ACTIVE.value,
        **columns,
    }


def _founded(c: Context, **columns: Any) -> dict[str, Any]:
    return _state_company(
        c,
        **{
            "origin": StateCompanyOrigin.FOUNDED.value,
            "size": StateCompanySize.SMALL.value,
            "mean_return": Decimal("0.1"),
            "seed": 1,
            "founded_on": DAY,
            **columns,
        },
    )


def _log(c: Context, **columns: Any) -> dict[str, Any]:
    return {
        "simulation_id": c.simulation_id,
        "player_id": c.player_id,
        "event_date": DAY,
        "kind": StrategyLogKind.DISABLED.value,
        "quantity": Decimal(0),
        **columns,
    }


def _order(c: Context, **columns: Any) -> dict[str, Any]:
    return _log(
        c,
        **{
            "kind": StrategyLogKind.ORDER.value,
            "strategy_key": StrategyKey.FIXED_INCOME.value,
            "action": StrategyAction.BUY.value,
            "status": StrategyOrderStatus.EXECUTED.value,
            "stock_id": c.stock_id,
            "quantity": Decimal(1),
            **columns,
        },
    )


def _enabled(c: Context, **columns: Any) -> dict[str, Any]:
    return _log(
        c,
        **{
            "kind": StrategyLogKind.ENABLED.value,
            "strategy_key": StrategyKey.FIXED_INCOME.value,
            "params": {},
            **columns,
        },
    )


@dataclass
class Rule:
    """Uma linha que a regra aceita e as que ela recusa, cada uma quebrando só essa regra."""

    model: type
    accepted: Callable[[Context], dict[str, Any]]
    refused: list[Callable[[Context], dict[str, Any]]]


RULES: dict[str, Rule] = {
    "event_cashflow_stock_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c, event_type=CashflowEventType.DIVIDEND.value, stock_id=c.stock_id
        ),
        [lambda c: _cashflow(c, event_type=CashflowEventType.DIVIDEND.value)],
    ),
    "event_cashflow_quantity_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.STOCK_BUY.value,
            stock_id=c.stock_id,
            quantity=Decimal(1),
        ),
        [
            lambda c: _cashflow(
                c, event_type=CashflowEventType.STOCK_BUY.value, stock_id=c.stock_id
            ),
            lambda c: _cashflow(c, quantity=Decimal(1)),
        ],
    ),
    "event_cashflow_covered_type_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.FIXED_INCOME_AUTO_REDEEM.value,
            covered_type=CashflowEventType.CAPITAL_INCOME.value,
        ),
        [
            lambda c: _cashflow(
                c, event_type=CashflowEventType.FIXED_INCOME_AUTO_REDEEM.value
            ),
            lambda c: _cashflow(c, covered_type=CashflowEventType.CAPITAL_INCOME.value),
        ],
    ),
    "event_cashflow_life_event_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.UNEXPECTED_EXPENSE.value,
            life_event=LifeEventKey.REPAIR.value,
        ),
        [
            lambda c: _cashflow(
                c, event_type=CashflowEventType.UNEXPECTED_EXPENSE.value
            ),
            lambda c: _cashflow(c, life_event=LifeEventKey.REPAIR.value),
        ],
    ),
    "event_cashflow_profession_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.PROFESSION_SWITCHED.value,
            profession=Profession.CLT.value,
        ),
        [
            lambda c: _cashflow(
                c, event_type=CashflowEventType.PROFESSION_SWITCHED.value
            ),
            lambda c: _cashflow(c, profession=Profession.CLT.value),
        ],
    ),
    "event_cashflow_profession_action_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.PROFESSION_ACTION.value,
            profession_action=ProfessionAction.SET_PRICE.value,
        ),
        [
            lambda c: _cashflow(
                c, event_type=CashflowEventType.PROFESSION_ACTION.value
            ),
            lambda c: _cashflow(c, profession_action=ProfessionAction.SET_PRICE.value),
        ],
    ),
    "event_cashflow_derivative_code_by_type_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.FUTURE_GAIN.value,
            derivative_code="WINZ26",
        ),
        [lambda c: _cashflow(c, derivative_code="WINZ26")],
    ),
    "event_cashflow_property_by_action_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.PROFESSION_ACTION.value,
            profession_action=ProfessionAction.SELL_CAPITAL.value,
        ),
        [
            lambda c: _cashflow(
                c,
                event_type=CashflowEventType.PROFESSION_ACTION.value,
                profession_action=ProfessionAction.SELL_CAPITAL.value,
                property_rent=Decimal(1),
            ),
            lambda c: _cashflow(
                c,
                event_type=CashflowEventType.PROFESSION_ACTION.value,
                profession_action=ProfessionAction.SELL_CAPITAL.value,
                igpm_rate=Decimal("0.01"),
            ),
        ],
    ),
    "event_cashflow_profession_detail_by_action_check": Rule(
        EventCashflow,
        lambda c: _cashflow(
            c,
            event_type=CashflowEventType.PROFESSION_ACTION.value,
            profession_action=ProfessionAction.SET_PRICE.value,
            price_deviation=Decimal("0.5"),
        ),
        [
            lambda c: _cashflow(
                c,
                event_type=CashflowEventType.PROFESSION_ACTION.value,
                profession_action=ProfessionAction.SET_PRICE.value,
                sold_share=Decimal(1),
            ),
            lambda c: _cashflow(
                c,
                event_type=CashflowEventType.PROFESSION_ACTION.value,
                profession_action=ProfessionAction.SELL_CAPITAL.value,
                price_deviation=Decimal("0.5"),
            ),
            lambda c: _cashflow(
                c,
                event_type=CashflowEventType.PROFESSION_ACTION.value,
                profession_action=ProfessionAction.SET_PRICE.value,
                locked_dollar=Decimal(5),
                spot_dollar=Decimal(4),
            ),
            lambda c: _cashflow(c, commission_capped=True),
        ],
    ),
    "event_equity_quantity_by_type_check": Rule(
        EventEquity,
        _equity,
        [
            lambda c: _equity(c, quantity=Decimal(0)),
            lambda c: _equity(c, price=Decimal(10)),
            lambda c: _equity(
                c, event_type=EquityEventType.BUY.value, price=Decimal(10)
            ),
        ],
    ),
    "event_credit_installment_by_type_check": Rule(
        EventCredit,
        lambda c: _credit(
            c,
            event_type=CreditEventType.INSTALLMENT_PAID.value,
            installment_number=1,
        ),
        [
            lambda c: _credit(c, event_type=CreditEventType.INSTALLMENT_PAID.value),
            lambda c: _credit(c, installment_number=1),
        ],
    ),
    "event_credit_prepayment_mode_by_type_check": Rule(
        EventCredit,
        lambda c: _credit(
            c,
            event_type=CreditEventType.PREPAYMENT.value,
            prepayment_mode=PrepaymentMode.SHORTEN_TERM.value,
        ),
        [
            lambda c: _credit(c, event_type=CreditEventType.PREPAYMENT.value),
            lambda c: _credit(c, prepayment_mode=PrepaymentMode.SHORTEN_TERM.value),
        ],
    ),
    "loans_grade_by_kind_check": Rule(
        Loans,
        lambda c: _loan(c, kind=LoanKind.CREDIT.value, grade="AAA"),
        [
            lambda c: _loan(c, kind=LoanKind.CREDIT.value),
            lambda c: _loan(c, kind=LoanKind.PAYROLL.value, grade="AAA"),
        ],
    ),
    "strategy_logs_action_by_kind_check": Rule(
        StrategyLog,
        _order,
        [lambda c: _log(c, action=StrategyAction.BUY.value)],
    ),
    "strategy_logs_status_by_kind_check": Rule(
        StrategyLog,
        _order,
        [lambda c: _log(c, status=StrategyOrderStatus.EXECUTED.value)],
    ),
    "strategy_logs_order_columns_by_kind_check": Rule(
        StrategyLog,
        lambda c: _order(c, price=Decimal(10)),
        [lambda c: _log(c, price=Decimal(10))],
    ),
    "strategy_logs_target_by_action_check": Rule(
        StrategyLog,
        _order,
        [lambda c: _order(c, action=StrategyAction.INVEST.value, quantity=None)],
    ),
    "strategy_logs_params_by_kind_check": Rule(
        StrategyLog,
        _enabled,
        [
            lambda c: _enabled(c, params=None),
            lambda c: _log(c, params={}),
        ],
    ),
    "strategy_logs_key_by_kind_check": Rule(
        StrategyLog,
        _enabled,
        [
            lambda c: _enabled(c, strategy_key=None),
            lambda c: _log(c, strategy_key=StrategyKey.FIXED_INCOME.value),
        ],
    ),
    "strategy_logs_error_by_kind_check": Rule(
        StrategyLog,
        lambda c: _enabled(
            c,
            kind=StrategyLogKind.ERROR.value,
            quantity=None,
            reason="Falhou",
            detail="Detalhe",
        ),
        [
            lambda c: _enabled(
                c,
                kind=StrategyLogKind.ERROR.value,
                quantity=None,
                reason="Falhou",
            )
        ],
    ),
    "strategy_logs_quantity_by_kind_check": Rule(
        StrategyLog,
        _order,
        [
            lambda c: _order(c, quantity=None),
            lambda c: _enabled(c, quantity=None),
            lambda c: _enabled(
                c, kind=StrategyLogKind.PARAMS.value, quantity=Decimal(1)
            ),
        ],
    ),
    "house_recommendations_resolution_check": Rule(
        HouseRecommendations,
        lambda c: _recommendation(
            c,
            result=HouseResult.HIT.value,
            result_price=Decimal(11),
            resolved_on=DAY,
        ),
        [
            lambda c: _recommendation(c, result=HouseResult.HIT.value),
            lambda c: _recommendation(c, result_price=Decimal(11), resolved_on=DAY),
        ],
    ),
    "venture_issuances_preference_by_kind_check": Rule(
        VentureIssuances,
        _opening,
        [
            lambda c: _opening(c, preference_ends_on=DAY),
            lambda c: _opening(c, book_price=Decimal(110)),
            lambda c: _issuance(c, preference_ends_on=None),
            lambda c: _issuance(c, preference_ends_on=None, book_price=None),
        ],
    ),
    "venture_assemblies_candidate_by_agenda_check": Rule(
        VentureAssemblies,
        _assembly,
        [lambda c: _assembly(c, candidate_player_id=None)],
    ),
    "fund_assembly_terms_fees_by_agenda_check": Rule(
        FundAssemblyTerms,
        _fee_terms,
        [
            lambda c: _fee_terms(c, proposed_performance_fee=None),
            lambda c: _merge_terms(c, previous_management_fee=Decimal("0.02")),
        ],
    ),
    "fund_assembly_terms_risk_types_by_agenda_check": Rule(
        FundAssemblyTerms,
        _risk_terms,
        [
            lambda c: _risk_terms(c, proposed_risk_type=None),
            lambda c: _merge_terms(c, previous_risk_type=FundRiskType.STOCK.value),
        ],
    ),
    "fund_assembly_terms_partner_by_agenda_check": Rule(
        FundAssemblyTerms,
        _merge_terms,
        [
            lambda c: _merge_terms(c, partner_fund_id=None),
            lambda c: _fee_terms(c, partner_fund_id=c.fund_id),
        ],
    ),
    "fund_assembly_terms_shortfall_by_agenda_check": Rule(
        FundAssemblyTerms,
        lambda c: _merge_terms(c, merge_shortfall=Decimal(1)),
        [lambda c: _fee_terms(c, merge_shortfall=Decimal(1))],
    ),
    "fund_comanager_events_share_by_kind_check": Rule(
        FundComanagerEvents,
        _comanager_event,
        [
            lambda c: _comanager_event(c, share=None),
            lambda c: _comanager_event(c, kind=FundComanagerEventKind.LEFT.value),
        ],
    ),
    "venture_assemblies_closed_by_status_check": Rule(
        VentureAssemblies,
        lambda c: _assembly(c, status=FundAssemblyStatus.APPROVED.value, closed_on=DAY),
        [
            lambda c: _assembly(c, status=FundAssemblyStatus.APPROVED.value),
            lambda c: _assembly(c, closed_on=DAY),
        ],
    ),
    "fund_comanagers_since_by_status_check": Rule(
        FundComanagers,
        _comanager,
        [
            lambda c: _comanager(c, since=None),
            lambda c: _comanager(c, status=FundComanagerStatus.INVITED.value),
        ],
    ),
    "state_companies_size_by_origin_check": Rule(
        StateCompanies,
        _founded,
        [
            lambda c: _founded(c, size=None),
            lambda c: _state_company(c, size=StateCompanySize.SMALL.value),
        ],
    ),
    "state_companies_founding_by_origin_check": Rule(
        StateCompanies,
        _founded,
        [
            lambda c: _founded(c, seed=None),
            lambda c: _state_company(c, seed=1),
        ],
    ),
    "state_companies_offer_by_status_check": Rule(
        StateCompanies,
        lambda c: _state_company(
            c, status=StateCompanyStatus.PRIVATIZING.value, offer_opened_on=DAY
        ),
        [
            lambda c: _state_company(c, status=StateCompanyStatus.PRIVATIZING.value),
            lambda c: _state_company(c, offer_opened_on=DAY),
        ],
    ),
    "state_companies_privatization_by_status_check": Rule(
        StateCompanies,
        lambda c: _state_company(
            c,
            status=StateCompanyStatus.PRIVATIZED.value,
            offer_opened_on=DAY,
            privatized_on=DAY,
            proceeds=Decimal(1),
        ),
        [
            lambda c: _state_company(
                c,
                status=StateCompanyStatus.PRIVATIZED.value,
                offer_opened_on=DAY,
                privatized_on=DAY,
            ),
            lambda c: _state_company(c, proceeds=Decimal(1)),
        ],
    ),
    "real_estate_properties_sold_on_by_status_check": Rule(
        RealEstateProperties,
        lambda c: _property(c, status=PropertyStatus.SOLD.value, sold_on=DAY),
        [
            lambda c: _property(c, status=PropertyStatus.SOLD.value),
            lambda c: _property(c, sold_on=DAY),
        ],
    ),
    "real_estate_properties_vacant_since_by_status_check": Rule(
        RealEstateProperties,
        lambda c: _property(c, status=PropertyStatus.VACANT.value, vacant_since=DAY),
        [
            lambda c: _property(c, status=PropertyStatus.VACANT.value),
            lambda c: _property(c, vacant_since=DAY),
        ],
    ),
    "real_estate_properties_sale_due_by_status_check": Rule(
        RealEstateProperties,
        lambda c: _property(c, status=PropertyStatus.SELLING.value, sale_due=DAY),
        [
            lambda c: _property(c, status=PropertyStatus.SELLING.value),
            lambda c: _property(c, sale_due=DAY),
        ],
    ),
    "supply_contracts_term_by_status_check": Rule(
        SupplyContracts,
        lambda c: _supply_contract(
            c,
            status=SupplyContractStatus.ACTIVE.value,
            starts_on=DAY,
            ends_on=DAY,
        ),
        [
            lambda c: _supply_contract(c, status=SupplyContractStatus.ACTIVE.value),
            lambda c: _supply_contract(c, starts_on=DAY, ends_on=DAY),
            lambda c: _supply_contract(
                c, status=SupplyContractStatus.ACTIVE.value, starts_on=DAY
            ),
        ],
    ),
}


@pytest.mark.parametrize("name", RULES)
def test_the_check_takes_the_row_that_follows_the_rule(
    database: Engine, context: Context, name: str
):
    rule = RULES[name]

    with Session(database) as session:
        session.add(rule.model(**rule.accepted(context)))
        session.commit()


@pytest.mark.parametrize("name", RULES)
def test_the_check_refuses_the_row_that_breaks_the_rule(
    database: Engine, context: Context, name: str
):
    rule = RULES[name]

    for refused in rule.refused:
        with (
            Session(database) as session,
            pytest.raises(IntegrityError, match=name),
        ):
            session.add(rule.model(**refused(context)))
            session.commit()


def _declared_checks() -> set[str]:
    return {
        str(constraint.name)
        for table in Base.metadata.tables.values()
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint) and constraint.name
    }


def test_every_rule_names_a_check_of_the_models():
    assert set(RULES) <= _declared_checks()


def test_every_check_by_type_has_its_rule():
    by_type = {
        name
        for name in _declared_checks()
        if "_by_" in name and not name.startswith("players_")
    }

    assert by_type <= set(RULES)


def test_the_migrated_database_has_every_check_of_the_models(database: Engine):
    with database.connect() as connection:
        existing = set(
            connection.execute(
                text("SELECT conname FROM pg_constraint WHERE contype = 'c'")
            ).scalars()
        )

    assert _declared_checks() <= existing


# A chave do lançamento de caixa vai para a coluna do tipo que a guarda e volta como `life_event_key`


@pytest.mark.parametrize(
    ("event_type", "key", "column"),
    [
        (CashflowEventType.UNEXPECTED_EXPENSE, LifeEventKey.REPAIR.value, "life_event"),
        (CashflowEventType.UNEXPECTED_INCOME, LifeEventKey.BOOM.value, "life_event"),
        (CashflowEventType.PROFESSION_SWITCHED, Profession.CLT.value, "profession"),
        (
            CashflowEventType.PROFESSION_ACTION,
            ProfessionAction.SET_PRICE.value,
            "profession_action",
        ),
        (
            CashflowEventType.PROFESSION_EXPENSE,
            ProfessionAction.EXPORT_MIX.value,
            "profession_action",
        ),
    ],
)
def test_the_key_goes_to_the_column_of_its_type_and_reads_back(
    database: Engine,
    context: Context,
    event_type: CashflowEventType,
    key: str,
    column: str,
):
    columns = ("life_event", "profession", "profession_action")

    repository.event.insert_many(
        [
            CashflowEventDTO(
                simulation_id=context.simulation_id,
                player_id=context.player_id,
                event_date=DAY,
                event_type=event_type,
                amount=Decimal(1),
                life_event_key=key,
            )
        ]
    )

    with database.connect() as connection:
        stored = (
            connection.execute(
                text(
                    "SELECT life_event::text, profession::text, profession_action::text FROM event_cashflow"
                )
            )
            .mappings()
            .one()
        )
    read = repository.event.get_cashflow_events(
        context.simulation_id, context.player_id
    )
    assert {name: stored[name] for name in columns if stored[name]} == {column: key}
    assert [event.life_event_key for event in read] == [key]


def test_every_composite_profession_action_is_in_the_enum():
    names = {action.value for action in ProfessionAction}

    enroll = {f"{ENROLL_PREFIX}{step.value.lower()}" for step in AcademicStep}
    conclude = {f"{CONCLUDE_PREFIX}{step.value.lower()}" for step in AcademicStep}
    switch = {f"{SECTOR_PREFIX}{sector.value.lower()}" for sector in SECTORS}
    assert (enroll | conclude | switch) <= names


def test_every_kind_the_action_requests_accept_is_in_the_enum():
    names = {action.value for action in ProfessionAction}

    for step in AcademicStep:
        if step is not AcademicStep.GRADUATION:
            assert EnrollStep(kind=f"{ENROLL_PREFIX}{step.value.lower()}").kind in names
    for sector in SECTORS:
        assert SwitchSector(kind=f"{SECTOR_PREFIX}{sector.value.lower()}").kind in names


def test_every_strategy_and_achievement_of_the_app_has_its_enum_member():
    assert set(STRATEGIES) == set(StrategyKey)
    assert {achievement.code for achievement in CATALOG} == set(AchievementCode)


# O tipo enum do banco tem os mesmos rótulos que os valores do enum do Python


def test_every_enum_type_of_the_database_lists_the_values_of_the_models(
    database: Engine,
):
    declared = {
        column.type.name: tuple(column.type.enums)
        for table in Base.metadata.tables.values()
        for column in table.columns
        if isinstance(column.type, SqlEnum) and column.type.name
    }
    with database.connect() as connection:
        rows = connection.execute(
            text(
                "SELECT t.typname, e.enumlabel FROM pg_enum e"
                " JOIN pg_type t ON t.oid = e.enumtypid ORDER BY t.typname, e.enumsortorder"
            )
        ).all()
    stored: dict[str, list[str]] = {}
    for name, label in rows:
        stored.setdefault(name, []).append(label)

    assert {name: tuple(stored[name]) for name in declared} == declared


# A transição do imóvel zera as colunas do estado que ele deixa


def _stored_property(database: Engine, property_id: int) -> RealEstateProperties:
    with Session(database) as session:
        row = session.get_one(RealEstateProperties, property_id)
        session.expunge(row)
        return row


def test_a_property_transition_clears_the_columns_of_the_status_it_leaves(
    database: Engine, context: Context
):
    [house] = repository.real_estate.insert(
        context.simulation_id,
        context.player_id,
        [
            PropertyDraft(
                size=PropertySize.STUDIO,
                name="Apto",
                base_price=Decimal(100000),
                offer_month=None,
                contract_rent=Decimal(500),
                contract_start=DAY,
            )
        ],
    )

    repository.real_estate.vacate(house.id, DAY)
    vacant = _stored_property(database, house.id)
    assert (vacant.status, vacant.vacant_since) == (PropertyStatus.VACANT.value, DAY)

    repository.real_estate.rent(house.id, Decimal(600), DAY)
    rented = _stored_property(database, house.id)
    assert (rented.status, rented.vacant_since) == (PropertyStatus.RENTED.value, None)

    repository.real_estate.vacate(house.id, DAY)
    repository.real_estate.put_on_sale(house.id, DAY)
    selling = _stored_property(database, house.id)
    assert (selling.status, selling.vacant_since, selling.sale_due) == (
        PropertyStatus.SELLING.value,
        None,
        DAY,
    )

    repository.real_estate.remove([house.id], DAY)
    sold = _stored_property(database, house.id)
    assert (sold.status, sold.vacant_since, sold.sale_due, sold.sold_on) == (
        PropertyStatus.SOLD.value,
        None,
        None,
        DAY,
    )


def test_selling_everything_clears_the_columns_of_each_status(
    database: Engine, context: Context
):
    draft = PropertyDraft(
        size=PropertySize.HOUSE,
        name="Casa",
        base_price=Decimal(100000),
        offer_month=None,
        contract_rent=Decimal(500),
        contract_start=DAY,
    )
    first, second = repository.real_estate.insert(
        context.simulation_id, context.player_id, [draft, draft]
    )
    repository.real_estate.vacate(first.id, DAY)
    repository.real_estate.put_on_sale(second.id, DAY)

    repository.real_estate.clear(context.simulation_id, context.player_id, DAY)

    for house in (first, second):
        sold = _stored_property(database, house.id)
        assert (sold.vacant_since, sold.sale_due, sold.sold_on) == (None, None, DAY)


# A exclusão da partida leva junto a assembleia de fusão, que aponta para a outra gestora


def test_deleting_a_match_with_a_merge_assembly_removes_it_with_its_funds(
    database: Engine, context: Context
):
    partner_stock = repository.venture.claim_stock(
        context.simulation_id, "PART11", "Parceira", AssetClass.FUND
    )
    assert partner_stock is not None
    partner = repository.fund.create(
        simulation_id=context.simulation_id,
        stock=partner_stock,
        client_id=uuid.uuid4(),
        founder_player_id=context.player_id,
        manager_player_id=context.player_id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    repository.fund.create_assembly(
        context.fund_id,
        FundAssemblyDTO(
            id=0,
            agenda=FundAssemblyAgenda.MERGE,
            convener_player_id=context.player_id,
            candidate_player_id=None,
            previous_manager_player_id=context.player_id,
            status=FundAssemblyStatus.VOTING,
            called_on=DAY,
            started_on=DAY,
            ends_on=DAY,
            closed_on=None,
            in_favor_quotas=None,
            against_quotas=None,
            abstention_quotas=None,
            partner_fund_id=partner.id,
        ),
    )

    assert repository.simulation.delete(context.simulation_id)

    with database.connect() as connection:
        left = connection.execute(
            text(
                "SELECT (SELECT count(*) FROM venture_assemblies),"
                " (SELECT count(*) FROM fund_assembly_terms),"
                " (SELECT count(*) FROM funds), (SELECT count(*) FROM ventures)"
            )
        ).one()
    assert tuple(left) == (0, 0, 0, 0)
