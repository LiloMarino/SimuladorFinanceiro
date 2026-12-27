import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.fund import (
    DEFAULT_DISTRIBUTION_RATE,
    FundAssemblyDTO,
    FundDistributionDTO,
    FundDTO,
    FundInvestorPoolDTO,
)
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    EquityEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundInvestorGroup,
    FundRiskType,
    PlayerKind,
)
from backend.core.models.models import (
    EventEquity,
    FundAssemblyTerms,
    FundDistributions,
    FundInvestorPools,
    Funds,
    Players,
    Stock,
    Users,
    VentureAssemblies,
    Ventures,
)
from backend.core.repository.player_nickname import HAS_NICKNAME, PLAYER_NICKNAME
from backend.core.repository.ticker_claim import letters_taken
from backend.core.repository.venture import (
    add_venture,
    select_ventures,
    update_venture,
    venture_simulation,
    venture_values,
)

# A coluna do aplicado de cada grupo de investidores
_USED_COLUMNS = {group: f"used_{group.value.lower()}" for group in FundInvestorGroup}

# Colunas da linha de `funds` que mudam depois de a gestora nascer
_MUTABLE = (
    "leave_manager_player_id",
    "leave_heir_share",
    "takeover_offer_on",
    "management_fee",
    "performance_fee",
    "risk_type",
    "pending_management_fee",
    "pending_performance_fee",
    "pending_from",
    "high_water_mark",
    "high_water_mark_on",
    "last_performance_on",
    "distribution_rate",
    "pending_distribution_rate",
    "month_dividends",
    "month_interest",
    "month_sales_gain",
    "month_leverage_costs",
    "month_fees",
    "management_fee_payable",
    "performance_fee_payable",
    "merged_into_fund_id",
    "merged_on",
)

# Os campos da assembleia que moram em `fund_assembly_terms`
_TERM_FIELDS = (
    "previous_management_fee",
    "previous_performance_fee",
    "proposed_management_fee",
    "proposed_performance_fee",
    "previous_risk_type",
    "proposed_risk_type",
    "partner_fund_id",
    "absorbed",
    "merge_shortfall",
)


def _columns(row: Funds) -> dict:
    """Os campos da gestora que moram na linha de `funds`."""
    return {column: getattr(row, column) for column in _MUTABLE}


def _assembly_dto(
    row: VentureAssemblies, terms: FundAssemblyTerms | None
) -> FundAssemblyDTO:
    """A assembleia com o que as pautas da gestora levam a votação; a troca de gestor não leva nada."""
    fees_and_partner = {}
    if terms is not None:
        fees_and_partner = {
            "previous_management_fee": terms.previous_management_fee,
            "previous_performance_fee": terms.previous_performance_fee,
            "proposed_management_fee": terms.proposed_management_fee,
            "proposed_performance_fee": terms.proposed_performance_fee,
            "previous_risk_type": None
            if terms.previous_risk_type is None
            else FundRiskType(terms.previous_risk_type),
            "proposed_risk_type": None
            if terms.proposed_risk_type is None
            else FundRiskType(terms.proposed_risk_type),
            "partner_fund_id": terms.partner_fund_id,
            "absorbed": terms.absorbed,
            "merge_shortfall": terms.merge_shortfall,
        }
    return FundAssemblyDTO(
        id=row.id,
        agenda=FundAssemblyAgenda(row.agenda),
        convener_player_id=row.convener_player_id,
        candidate_player_id=row.candidate_player_id,
        previous_manager_player_id=row.previous_manager_player_id,
        status=FundAssemblyStatus(row.status),
        called_on=row.called_on,
        started_on=row.started_on,
        ends_on=row.ends_on,
        closed_on=row.closed_on,
        in_favor_quotas=row.in_favor_quotas,
        against_quotas=row.against_quotas,
        abstention_quotas=row.abstention_quotas,
        **fees_and_partner,
    )


def _equity_event(event: EventEquity, ticker: str) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=event.simulation_id,
        player_id=event.player_id,
        event_type=EquityEventType(event.event_type),
        ticker=ticker,
        quantity=event.quantity,
        price=event.price,
        event_date=event.event_date,
        impact_factor=event.impact_factor,
    )


class FundRepository:
    @transactional
    def letters_taken_by_asset(
        self, session: Session, ticker: str, simulation_id: int | None = None
    ) -> bool:
        """A conferência de `claim_stock` sem gravar: as quatro letras já são de um ativo do catálogo ou da partida.

        Sem `simulation_id` (a sala ainda não tem partida) vale só o catálogo.
        """
        return letters_taken(session, ticker, AssetClass.FUND, simulation_id)

    @transactional
    def create(
        self,
        session: Session,
        *,
        simulation_id: int,
        stock: StockDTO,
        client_id: uuid.UUID,
        founder_player_id: int,
        manager_player_id: int,
        management_fee: Decimal,
        performance_fee: Decimal,
        risk_type: FundRiskType = FundRiskType.CONSERVATIVE,
        manager_since: date | None = None,
    ) -> FundDTO:
        """Abre o jogador da gestora (sem usuário dono) e grava a gestora com zero cota."""
        venture = add_venture(
            session,
            simulation_id=simulation_id,
            kind=PlayerKind.FUND,
            stock=stock,
            client_id=client_id,
            founder_player_id=founder_player_id,
            manager_player_id=manager_player_id,
            manager_since=manager_since,
        )
        fund = Funds(
            id=venture.id,
            simulation_id=simulation_id,
            management_fee=management_fee,
            performance_fee=performance_fee,
            risk_type=risk_type.value,
            distribution_rate=DEFAULT_DISTRIBUTION_RATE,
            month_dividends=Decimal(0),
            month_interest=Decimal(0),
            month_sales_gain=Decimal(0),
            month_leverage_costs=Decimal(0),
            month_fees=Decimal(0),
            management_fee_payable=Decimal(0),
            performance_fee_payable=Decimal(0),
        )
        session.add(fund)
        session.flush()
        return FundDTO(**venture_values(venture, stock, client_id), **_columns(fund))

    @transactional
    def of_simulation(self, session: Session, simulation_id: int) -> list[FundDTO]:
        """As gestoras da partida, em ordem de criação, com a oferta de abertura de cada uma."""
        rows = session.execute(select_ventures(Funds, Funds.id, simulation_id)).all()
        return [
            FundDTO(
                **venture_values(venture, stock, client_id, offer, Decimal(sold)),
                **_columns(fund),
            )
            for venture, fund, stock, client_id, offer, sold in rows
        ]

    @transactional
    def team_names(self, session: Session, simulation_id: int) -> dict[int, str]:
        """O nome de cada equipe na aquisição hostil em equipes: o da gestora que o fundador dela fundou."""
        rows = session.execute(
            select(Players.team, Stock.name)
            .join(
                Ventures,
                (Ventures.simulation_id == Players.simulation_id)
                & (Ventures.founder_player_id == Players.id),
            )
            .join(Funds, Funds.id == Ventures.id)
            .join(Stock, Stock.id == Ventures.stock_id)
            .where(
                Players.simulation_id == simulation_id,
                Players.team.is_not(None),
            )
            .order_by(Ventures.id.desc())
        ).all()
        # Com várias gestoras do mesmo fundador, vale a primeira que ele fundou
        return {team: name for team, name in rows if team is not None}

    @transactional
    def save(self, session: Session, fund: FundDTO) -> None:
        """Grava o que muda na gestora: a parte comum e as taxas, o rendimento e a marca d'água."""
        update_venture(session, fund)
        session.execute(
            update(Funds)
            .where(Funds.id == fund.id)
            .values(
                {
                    column: fund.risk_type.value
                    if column == "risk_type"
                    else getattr(fund, column)
                    for column in _MUTABLE
                }
            )
        )

    @transactional
    def save_distribution(
        self, session: Session, fund_id: int, distribution: FundDistributionDTO
    ) -> None:
        """Grava o rendimento do mês: a data-com cria a linha e o pagamento completa os campos pagos."""
        values = {"fund_id": fund_id, **distribution.model_dump()}
        session.execute(
            insert(FundDistributions)
            .values(values)
            .on_conflict_do_update(
                index_elements=["fund_id", "cum_date"],
                set_={
                    k: v for k, v in values.items() if k not in ("fund_id", "cum_date")
                },
            )
        )

    @transactional
    def distributions(
        self, session: Session, fund_id: int, before: date
    ) -> list[FundDistributionDTO]:
        """Os rendimentos apurados antes de `before`, do mais antigo ao mais novo."""
        rows = session.execute(
            select(FundDistributions)
            .where(
                FundDistributions.fund_id == fund_id,
                FundDistributions.cum_date < before,
            )
            .order_by(FundDistributions.cum_date)
        ).scalars()
        return [FundDistributionDTO.model_validate(row) for row in rows]

    @transactional
    def drop_distributions_from(
        self, session: Session, fund_id: int, day: date
    ) -> None:
        """Apaga as datas-com de `day` em diante e desfaz os pagamentos dali: o dia refeito pela retomada recomeça limpo."""
        session.execute(
            delete(FundDistributions).where(
                FundDistributions.fund_id == fund_id,
                FundDistributions.cum_date >= day,
            )
        )
        session.execute(
            update(FundDistributions)
            .where(
                FundDistributions.fund_id == fund_id,
                FundDistributions.paid_on >= day,
            )
            .values(paid_per_quota=None, paid=None, paid_on=None)
        )

    @transactional
    def create_assembly(
        self, session: Session, fund_id: int, assembly: FundAssemblyDTO
    ) -> FundAssemblyDTO:
        """Grava a assembleia recém-convocada e, nas pautas da gestora, o que ela leva a votação; devolve com o id."""
        values = assembly.model_dump(exclude={"id", *_TERM_FIELDS})
        values["status"] = assembly.status.value
        values["agenda"] = assembly.agenda.value
        row = VentureAssemblies(
            simulation_id=venture_simulation(session, fund_id),
            venture_id=fund_id,
            **values,
        )
        session.add(row)
        session.flush()
        terms = None
        if assembly.agenda != FundAssemblyAgenda.REPLACE_MANAGER:
            values = assembly.model_dump(include=set(_TERM_FIELDS))
            for column in ("previous_risk_type", "proposed_risk_type"):
                if values[column] is not None:
                    values[column] = values[column].value
            terms = FundAssemblyTerms(
                assembly_id=row.id,
                simulation_id=row.simulation_id,
                agenda=row.agenda,
                **values,
            )
            session.add(terms)
            session.flush()
        return _assembly_dto(row, terms)

    @transactional
    def save_assembly(self, session: Session, assembly: FundAssemblyDTO) -> None:
        """Grava o que muda na assembleia: estado, datas, o placar e o que faltou na fusão."""
        session.execute(
            update(VentureAssemblies)
            .where(VentureAssemblies.id == assembly.id)
            .values(
                status=assembly.status.value,
                started_on=assembly.started_on,
                ends_on=assembly.ends_on,
                closed_on=assembly.closed_on,
                in_favor_quotas=assembly.in_favor_quotas,
                against_quotas=assembly.against_quotas,
                abstention_quotas=assembly.abstention_quotas,
            )
        )
        session.execute(
            update(FundAssemblyTerms)
            .where(FundAssemblyTerms.assembly_id == assembly.id)
            .values(merge_shortfall=assembly.merge_shortfall)
        )

    @transactional
    def assemblies(self, session: Session, fund_id: int) -> list[FundAssemblyDTO]:
        """As assembleias da gestora, da mais antiga à mais nova."""
        rows = session.execute(
            select(VentureAssemblies, FundAssemblyTerms)
            .outerjoin(
                FundAssemblyTerms,
                FundAssemblyTerms.assembly_id == VentureAssemblies.id,
            )
            .where(VentureAssemblies.venture_id == fund_id)
            .order_by(VentureAssemblies.id)
        ).all()
        return [_assembly_dto(row, terms) for row, terms in rows]

    @transactional
    def lost_founders(
        self, session: Session, simulation_ids: list[int]
    ) -> list[tuple[int, int, str, date | None]]:
        """Os fundadores que perderam a própria gestora, por assembleia ou porque ela quebrou
        nas mãos deles: simulação, id do jogador, apelido e o dia da primeira perda."""
        founder = (
            select(Ventures.simulation_id, Players.id, PLAYER_NICKNAME)
            .join(Funds, Funds.id == Ventures.id)
            .join(
                Players,
                (Players.simulation_id == Ventures.simulation_id)
                & (Players.id == Ventures.founder_player_id),
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .where(HAS_NICKNAME, Ventures.simulation_id.in_(simulation_ids))
        )
        replaced = founder.add_columns(VentureAssemblies.closed_on).join(
            VentureAssemblies,
            (VentureAssemblies.venture_id == Ventures.id)
            & (
                VentureAssemblies.previous_manager_player_id
                == Ventures.founder_player_id
            )
            & (VentureAssemblies.status == FundAssemblyStatus.REPLACED.value),
        )
        broken = founder.add_columns(Ventures.broken_on).where(
            Ventures.manager_player_id == Ventures.founder_player_id,
            Ventures.broken_on.is_not(None),
        )
        first: dict[tuple[int, int], tuple[str, date]] = {}
        for sim, user, name, day in (
            *session.execute(replaced).all(),
            *session.execute(broken).all(),
        ):
            if (sim, user) not in first or day < first[sim, user][1]:
                first[sim, user] = (name, day)
        return [(sim, user, name, day) for (sim, user), (name, day) in first.items()]

    @transactional
    def team_members(
        self, session: Session, simulation_ids: list[int]
    ) -> list[tuple[int, int, int, str]]:
        """Os jogadores com equipe nas partidas: simulação, id do jogador, equipe e apelido."""
        rows = session.execute(
            select(
                Players.simulation_id,
                Players.id,
                Players.team,
                PLAYER_NICKNAME,
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                Players.simulation_id.in_(simulation_ids),
                Players.team.is_not(None),
            )
        ).all()
        return [
            (sim, player, team, name)
            for sim, player, team, name in rows
            if team is not None
        ]

    @transactional
    def investor_pool(
        self, session: Session, simulation_id: int
    ) -> FundInvestorPoolDTO | None:
        """O bolso dos investidores da partida, ou None antes do primeiro aporte contado."""
        row = session.get(FundInvestorPools, simulation_id)
        if row is None:
            return None
        return FundInvestorPoolDTO(
            total=row.total,
            used={
                group: getattr(row, column) for group, column in _USED_COLUMNS.items()
            },
            returned=row.returned,
            counted={
                int(player_id): Decimal(amount)
                for player_id, amount in row.counted.items()
            },
        )

    @transactional
    def save_investor_pool(
        self, session: Session, simulation_id: int, pool: FundInvestorPoolDTO
    ) -> None:
        values = {
            "total": pool.total,
            **{column: pool.used[group] for group, column in _USED_COLUMNS.items()},
            "returned": pool.returned,
            "counted": {
                str(player_id): str(amount)
                for player_id, amount in pool.counted.items()
            },
        }
        session.execute(
            insert(FundInvestorPools)
            .values(simulation_id=simulation_id, **values)
            .on_conflict_do_update(index_elements=["simulation_id"], set_=values)
        )

    @transactional
    def quota_trades(
        self,
        session: Session,
        simulation_id: int,
        stock_id: int,
        player_id: int,
        limit: int,
    ) -> list[EquityEventDTO]:
        """As `limit` últimas compras e vendas da cota pela carteira, na ordem em que aconteceram."""
        rows = session.execute(
            select(EventEquity, Stock.ticker)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.player_id == player_id,
                EventEquity.stock_id == stock_id,
                EventEquity.event_type.in_(
                    [EquityEventType.BUY.value, EquityEventType.SELL.value]
                ),
            )
            .order_by(EventEquity.event_date.desc(), EventEquity.id.desc())
            .limit(limit)
        ).all()
        return [_equity_event(event, ticker) for event, ticker in reversed(rows)]

    @transactional
    def portfolio_equity_events(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[EquityEventDTO]:
        """Os eventos de renda variável da carteira na partida, na ordem em que aconteceram."""
        rows = session.execute(
            select(EventEquity, Stock.ticker)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.player_id == player_id,
            )
            .order_by(EventEquity.event_date, EventEquity.id)
        ).all()
        return [_equity_event(event, ticker) for event, ticker in rows]
