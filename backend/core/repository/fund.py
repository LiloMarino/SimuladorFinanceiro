import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.candle import CandleDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.fund import (
    DEFAULT_DISTRIBUTION_RATE,
    FundAssemblyDTO,
    FundAssemblyVoteDTO,
    FundBuybackDTO,
    FundDayDTO,
    FundDistributionDTO,
    FundDTO,
    FundIssuanceDTO,
    FundIssuanceRightDTO,
    FundOfferSaleDTO,
)
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    DataOrigin,
    EquityEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundBuybackState,
    PlayerKind,
)
from backend.core.models.models import (
    EventEquity,
    FundAssemblies,
    FundAssemblyVotes,
    FundBuybacks,
    FundDays,
    FundDistributions,
    FundIssuanceRights,
    FundIssuances,
    FundOfferSales,
    Funds,
    Players,
    Stock,
    StockPriceHistory,
    Users,
)
from backend.core.repository.player import add_account_player
from backend.core.repository.player_nickname import HAS_NICKNAME, PLAYER_NICKNAME
from backend.core.repository.ticker_claim import claim_stock, letters_taken

# Colunas da linha de `funds` que mudam depois de a gestora nascer
_MUTABLE = (
    "manager_player_id",
    "manager_since",
    "leave_manager_player_id",
    "leave_heir_share",
    "quotas",
    "maker_quotas",
    "maker_cash",
    "offer_remaining",
    "listed_on",
    "offer_quotas",
    "offer_price",
    "offer_closed_on",
    "takeover_offer_on",
    "management_fee",
    "performance_fee",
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
    "month_fees",
    "management_fee_payable",
    "performance_fee_payable",
    "merged_into_fund_id",
    "merged_on",
)


def _to_dto(fund: Funds, stock: StockDTO | Stock, client_id: uuid.UUID) -> FundDTO:
    """A gestora com o ticker e o nome da cota dela: o nome mora na linha de `stock`."""
    return FundDTO(
        ticker=stock.ticker,
        name=stock.name,
        client_id=client_id,
        **{k: getattr(fund, k) for k in _columns()},
    )


def _assembly_dto(row: FundAssemblies) -> FundAssemblyDTO:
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
        previous_management_fee=row.previous_management_fee,
        previous_performance_fee=row.previous_performance_fee,
        proposed_management_fee=row.proposed_management_fee,
        proposed_performance_fee=row.proposed_performance_fee,
        partner_fund_id=row.partner_fund_id,
        absorbed=row.absorbed,
        merge_shortfall=row.merge_shortfall,
    )


def _columns() -> list[str]:
    return [
        "id",
        "stock_id",
        "founder_player_id",
        *_MUTABLE,
    ]


def _equity_event(event: EventEquity, ticker: str) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=event.simulation_id,
        player_id=event.player_id,
        event_type=EquityEventType(event.event_type),
        ticker=ticker,
        quantity=event.quantity,
        price=event.price,
        event_date=event.event_date,
        created_at=event.created_at,
    )


def _issuance_dto(row: FundIssuances, sold: Decimal) -> FundIssuanceDTO:
    """A emissão com as cotas vendidas, que vêm da soma das vendas e não da linha."""
    return FundIssuanceDTO(
        id=row.id,
        announced_on=row.announced_on,
        quotas=row.quotas,
        price=row.price,
        preference_ends_on=row.preference_ends_on,
        ends_on=row.ends_on,
        sold=sold,
        closed_on=row.closed_on,
        book_price=row.book_price,
    )


def fund_simulation(session: Session, fund_id: int) -> int:
    """A partida da gestora: as linhas dela levam a mesma partida nas chaves compostas."""
    return session.execute(
        select(Funds.simulation_id).where(Funds.id == fund_id)
    ).scalar_one()


class FundRepository:
    @transactional
    def claim_stock(
        self, session: Session, simulation_id: int, ticker: str, name: str
    ) -> StockDTO | None:
        """A linha de `stock` da cota de uma gestora da partida; None quando as letras são de um ativo."""
        return claim_stock(session, ticker, name, AssetClass.FUND, simulation_id)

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
        manager_since: date | None = None,
    ) -> FundDTO:
        """Abre o jogador da gestora (sem usuário dono) e grava a gestora com zero cota."""
        now = datetime.now(UTC)
        player = add_account_player(session, simulation_id, PlayerKind.FUND, client_id)
        fund = Funds(
            id=player.id,
            simulation_id=simulation_id,
            stock_id=stock.id,
            founder_player_id=founder_player_id,
            manager_player_id=manager_player_id,
            management_fee=management_fee,
            performance_fee=performance_fee,
            manager_since=manager_since,
            distribution_rate=DEFAULT_DISTRIBUTION_RATE,
            month_dividends=Decimal(0),
            month_interest=Decimal(0),
            month_sales_gain=Decimal(0),
            month_fees=Decimal(0),
            management_fee_payable=Decimal(0),
            performance_fee_payable=Decimal(0),
            created_at=now,
        )
        session.add(fund)
        session.flush()
        return _to_dto(fund, stock, client_id)

    @transactional
    def of_simulation(self, session: Session, simulation_id: int) -> list[FundDTO]:
        """As gestoras da partida, em ordem de criação."""
        rows = session.execute(
            select(Funds, Stock, Players.client_id)
            .join(Stock, Stock.id == Funds.stock_id)
            .join(Players, Players.id == Funds.id)
            .where(Funds.simulation_id == simulation_id)
            .order_by(Funds.id)
        ).all()
        return [_to_dto(fund, stock, client_id) for fund, stock, client_id in rows]

    @transactional
    def team_names(self, session: Session, simulation_id: int) -> dict[int, str]:
        """O nome de cada equipe na aquisição hostil em equipes: o da gestora que o fundador dela fundou."""
        rows = session.execute(
            select(Players.team, Stock.name)
            .join(
                Funds,
                (Funds.simulation_id == Players.simulation_id)
                & (Funds.founder_player_id == Players.id),
            )
            .join(Stock, Stock.id == Funds.stock_id)
            .where(
                Players.simulation_id == simulation_id,
                Players.team.is_not(None),
            )
            .order_by(Funds.id.desc())
        ).all()
        # Com várias gestoras do mesmo fundador, vale a primeira que ele fundou
        return {team: name for team, name in rows if team is not None}

    @transactional
    def save(self, session: Session, fund: FundDTO) -> None:
        """Grava as colunas que mudam: cotas, formador, oferta, taxas, rendimento e marca d'água."""
        session.execute(
            update(Funds)
            .where(Funds.id == fund.id)
            .values({column: getattr(fund, column) for column in _MUTABLE})
        )

    @transactional
    def save_day(self, session: Session, fund_id: int, day: FundDayDTO) -> None:
        """Grava o fechamento do pregão; refazer o dia troca a linha."""
        values = {"fund_id": fund_id, **day.model_dump()}
        session.execute(
            insert(FundDays)
            .values(values)
            .on_conflict_do_update(
                index_elements=["fund_id", "day"],
                set_={k: v for k, v in values.items() if k not in ("fund_id", "day")},
            )
        )

    @transactional
    def days(
        self, session: Session, fund_id: int, before: date, limit: int
    ) -> list[FundDayDTO]:
        """Os últimos `limit` fechamentos antes de `before`, do mais antigo ao mais recente."""
        rows = session.execute(
            select(FundDays)
            .where(FundDays.fund_id == fund_id, FundDays.day < before)
            .order_by(FundDays.day.desc())
            .limit(limit)
        ).scalars()
        return [FundDayDTO.model_validate(row) for row in reversed(list(rows))]

    @transactional
    def days_of_portfolio(
        self,
        session: Session,
        player_id: int,
        before: date | None = None,
        last: int | None = None,
    ) -> list[FundDayDTO]:
        """Os fechamentos da gestora dona da carteira, em ordem de data; com `last`, só os `last` mais recentes antes de `before`."""
        stmt = (
            select(FundDays)
            .join(Funds, Funds.id == FundDays.fund_id)
            .where(Funds.id == player_id)
        )
        if before is not None:
            stmt = stmt.where(FundDays.day < before)
        if last is None:
            rows = session.scalars(stmt.order_by(FundDays.day)).all()
        else:
            recent = stmt.order_by(FundDays.day.desc()).limit(last)
            rows = list(reversed(session.scalars(recent).all()))
        return [FundDayDTO.model_validate(row) for row in rows]

    @transactional
    def drop_days_from(self, session: Session, fund_id: int, day: date) -> None:
        """Apaga os fechamentos de `day` em diante: o dia refeito pela retomada recomeça limpo."""
        session.execute(
            delete(FundDays).where(FundDays.fund_id == fund_id, FundDays.day >= day)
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
                index_elements=["fund_id", "data_com"],
                set_={
                    k: v for k, v in values.items() if k not in ("fund_id", "data_com")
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
                FundDistributions.data_com < before,
            )
            .order_by(FundDistributions.data_com)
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
                FundDistributions.data_com >= day,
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
    def record_offer_sale(
        self, session: Session, fund_id: int, sale: FundOfferSaleDTO
    ) -> None:
        """Grava uma venda da oferta pública no momento em que acontece."""
        session.add(
            FundOfferSales(
                simulation_id=fund_simulation(session, fund_id),
                fund_id=fund_id,
                **sale.model_dump(),
            )
        )

    @transactional
    def offer_sales(self, session: Session, fund_id: int) -> list[FundOfferSaleDTO]:
        """As vendas da oferta pública de abertura, na ordem em que aconteceram."""
        rows = session.execute(
            select(FundOfferSales)
            .where(
                FundOfferSales.fund_id == fund_id,
                FundOfferSales.issuance_id.is_(None),
            )
            .order_by(FundOfferSales.id)
        ).scalars()
        return [FundOfferSaleDTO.model_validate(row) for row in rows]

    @transactional
    def issuance_sales(
        self, session: Session, issuance_id: int
    ) -> list[FundOfferSaleDTO]:
        """As vendas de uma emissão (preferência e sobra), na ordem em que aconteceram."""
        rows = session.execute(
            select(FundOfferSales)
            .where(FundOfferSales.issuance_id == issuance_id)
            .order_by(FundOfferSales.id)
        ).scalars()
        return [FundOfferSaleDTO.model_validate(row) for row in rows]

    @transactional
    def create_issuance(
        self,
        session: Session,
        fund_id: int,
        issuance: FundIssuanceDTO,
        rights: list[FundIssuanceRightDTO],
    ) -> FundIssuanceDTO:
        """Grava o anúncio de uma emissão com o retrato dos direitos; devolve com o id."""
        # As cotas vendidas não são coluna: são a soma das vendas da emissão
        values = issuance.model_dump(exclude={"id", "sold"})
        row = FundIssuances(
            simulation_id=fund_simulation(session, fund_id),
            fund_id=fund_id,
            **values,
        )
        session.add(row)
        session.flush()
        session.add_all(
            FundIssuanceRights(
                simulation_id=row.simulation_id,
                issuance_id=row.id,
                **right.model_dump(),
            )
            for right in rights
        )
        return _issuance_dto(row, Decimal(0))

    @transactional
    def save_issuance(
        self,
        session: Session,
        issuance: FundIssuanceDTO,
        rights: list[FundIssuanceRightDTO],
    ) -> None:
        """Grava o que muda na emissão: o fechamento e o que cada jogador já comprou."""
        session.execute(
            update(FundIssuances)
            .where(FundIssuances.id == issuance.id)
            .values(closed_on=issuance.closed_on)
        )
        if rights:
            session.execute(
                update(FundIssuanceRights),
                [
                    {
                        "issuance_id": issuance.id,
                        "player_id": right.player_id,
                        "bought": right.bought,
                    }
                    for right in rights
                ],
            )

    @transactional
    def issuances(self, session: Session, fund_id: int) -> list[FundIssuanceDTO]:
        """As emissões da gestora, da mais antiga à mais nova; as cotas vendidas são a soma das vendas da emissão."""
        sold = (
            select(
                FundOfferSales.issuance_id.label("issuance_id"),
                func.sum(FundOfferSales.quotas).label("sold"),
            )
            .where(
                FundOfferSales.fund_id == fund_id,
                FundOfferSales.issuance_id.is_not(None),
            )
            .group_by(FundOfferSales.issuance_id)
            .subquery()
        )
        rows = session.execute(
            select(FundIssuances, func.coalesce(sold.c.sold, 0))
            .outerjoin(sold, sold.c.issuance_id == FundIssuances.id)
            .where(FundIssuances.fund_id == fund_id)
            .order_by(FundIssuances.id)
        ).all()
        return [_issuance_dto(row, Decimal(total)) for row, total in rows]

    @transactional
    def issuance_rights(
        self, session: Session, issuance_id: int
    ) -> list[FundIssuanceRightDTO]:
        """Os direitos de preferência de uma emissão, um por jogador."""
        rows = session.execute(
            select(FundIssuanceRights)
            .where(FundIssuanceRights.issuance_id == issuance_id)
            .order_by(FundIssuanceRights.player_id)
        ).scalars()
        return [FundIssuanceRightDTO.model_validate(row) for row in rows]

    @transactional
    def create_buyback(
        self, session: Session, fund_id: int, buyback: FundBuybackDTO
    ) -> FundBuybackDTO:
        """Grava a recompra aberta; devolve com o id."""
        values = buyback.model_dump(exclude={"id"})
        values["state"] = buyback.state.value
        row = FundBuybacks(fund_id=fund_id, **values)
        session.add(row)
        session.flush()
        return FundBuybackDTO.model_validate(row)

    @transactional
    def save_buyback(self, session: Session, buyback: FundBuybackDTO) -> None:
        """Grava o andamento da recompra: cotas compradas, valor pago e estado."""
        session.execute(
            update(FundBuybacks)
            .where(FundBuybacks.id == buyback.id)
            .values(
                bought=buyback.bought,
                paid=buyback.paid,
                state=buyback.state.value,
            )
        )

    @transactional
    def buybacks(self, session: Session, fund_id: int) -> list[FundBuybackDTO]:
        """As recompras da gestora, da mais antiga à mais nova."""
        rows = session.execute(
            select(FundBuybacks)
            .where(FundBuybacks.fund_id == fund_id)
            .order_by(FundBuybacks.id)
        ).scalars()
        return [FundBuybackDTO.model_validate(row) for row in rows]

    @transactional
    def cancel_open_buybacks(self, session: Session, fund_id: int) -> None:
        """A retomada da partida desfaz as ordens abertas: a recompra em aberto fica cancelada."""
        session.execute(
            update(FundBuybacks)
            .where(
                FundBuybacks.fund_id == fund_id,
                FundBuybacks.state == FundBuybackState.OPEN.value,
            )
            .values(state=FundBuybackState.CANCELED.value)
        )

    @transactional
    def create_assembly(
        self, session: Session, fund_id: int, assembly: FundAssemblyDTO
    ) -> FundAssemblyDTO:
        """Grava a assembleia recém-convocada; devolve com o id."""
        values = assembly.model_dump(exclude={"id"})
        values["status"] = assembly.status.value
        values["agenda"] = assembly.agenda.value
        row = FundAssemblies(
            simulation_id=fund_simulation(session, fund_id),
            fund_id=fund_id,
            **values,
        )
        session.add(row)
        session.flush()
        return _assembly_dto(row)

    @transactional
    def save_assembly(self, session: Session, assembly: FundAssemblyDTO) -> None:
        """Grava o que muda na assembleia: estado, datas e o placar do fechamento."""
        session.execute(
            update(FundAssemblies)
            .where(FundAssemblies.id == assembly.id)
            .values(
                status=assembly.status.value,
                started_on=assembly.started_on,
                ends_on=assembly.ends_on,
                closed_on=assembly.closed_on,
                in_favor_quotas=assembly.in_favor_quotas,
                against_quotas=assembly.against_quotas,
                abstention_quotas=assembly.abstention_quotas,
                merge_shortfall=assembly.merge_shortfall,
            )
        )

    @transactional
    def assemblies(self, session: Session, fund_id: int) -> list[FundAssemblyDTO]:
        """As assembleias da gestora, da mais antiga à mais nova."""
        rows = session.execute(
            select(FundAssemblies)
            .where(FundAssemblies.fund_id == fund_id)
            .order_by(FundAssemblies.id)
        ).scalars()
        return [_assembly_dto(row) for row in rows]

    @transactional
    def save_assembly_vote(
        self, session: Session, assembly_id: int, vote: FundAssemblyVoteDTO
    ) -> None:
        """Grava o voto do cotista; votar de novo troca o voto."""
        simulation_id = session.execute(
            select(FundAssemblies.simulation_id).where(FundAssemblies.id == assembly_id)
        ).scalar_one()
        values = {
            "simulation_id": simulation_id,
            "assembly_id": assembly_id,
            **vote.model_dump(),
        }
        session.execute(
            insert(FundAssemblyVotes)
            .values(values)
            .on_conflict_do_update(
                index_elements=["assembly_id", "player_id"],
                set_={"in_favor": vote.in_favor, "voted_on": vote.voted_on},
            )
        )

    @transactional
    def assembly_votes(
        self, session: Session, assembly_id: int
    ) -> list[FundAssemblyVoteDTO]:
        """Os votos de uma assembleia, um por cotista."""
        rows = session.execute(
            select(FundAssemblyVotes)
            .where(FundAssemblyVotes.assembly_id == assembly_id)
            .order_by(FundAssemblyVotes.player_id)
        ).scalars()
        return [FundAssemblyVoteDTO.model_validate(row) for row in rows]

    @transactional
    def last_removal(
        self, session: Session, simulation_id: int, player_id: int
    ) -> date | None:
        """O dia em que `player_id` foi afastado da gestão de uma gestora da partida, o mais recente."""
        return session.execute(
            select(FundAssemblies.closed_on)
            .join(Funds, Funds.id == FundAssemblies.fund_id)
            .where(
                Funds.simulation_id == simulation_id,
                FundAssemblies.previous_manager_player_id == player_id,
                FundAssemblies.status == FundAssemblyStatus.REPLACED.value,
            )
            .order_by(FundAssemblies.closed_on.desc())
            .limit(1)
        ).scalar_one_or_none()

    @transactional
    def replaced_founders(
        self, session: Session, simulation_ids: list[int]
    ) -> list[tuple[int, int, str, date | None]]:
        """Os fundadores afastados da própria gestora por assembleia: simulação, id do jogador, apelido e o dia do primeiro afastamento."""
        rows = session.execute(
            select(
                Funds.simulation_id,
                Players.id,
                PLAYER_NICKNAME,
                func.min(FundAssemblies.closed_on),
            )
            .select_from(FundAssemblies)
            .join(Funds, Funds.id == FundAssemblies.fund_id)
            .join(
                Players,
                (Players.simulation_id == Funds.simulation_id)
                & (Players.id == Funds.founder_player_id),
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                Funds.simulation_id.in_(simulation_ids),
                FundAssemblies.previous_manager_player_id == Funds.founder_player_id,
                FundAssemblies.status == FundAssemblyStatus.REPLACED.value,
            )
            .group_by(Funds.simulation_id, Players.id, PLAYER_NICKNAME)
        ).all()
        return [(sim, user, name, day) for sim, user, name, day in rows]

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
    def drop_offer_sales_from(self, session: Session, fund_id: int, day: date) -> None:
        """Apaga as vendas de `day` em diante: o dia refeito pela retomada recomeça limpo."""
        session.execute(
            delete(FundOfferSales).where(
                FundOfferSales.fund_id == fund_id, FundOfferSales.day >= day
            )
        )

    @transactional
    def save_candle(
        self, session: Session, simulation_id: int, candle: CandleDTO
    ) -> None:
        """A vela da cota na série da própria partida: só ela enxerga esse preço."""
        values = {
            "stock_id": candle.id,
            "price_date": candle.price_date,
            "simulation_id": simulation_id,
            "open": candle.open,
            "high": candle.high,
            "low": candle.low,
            "close": candle.close,
            "volume": candle.volume,
            "origin": DataOrigin.GENERATED.value,
        }
        session.execute(
            insert(StockPriceHistory)
            .values(values)
            .on_conflict_do_update(
                index_elements=["stock_id", "price_date", "simulation_id"],
                set_={
                    k: v
                    for k, v in values.items()
                    if k not in ("stock_id", "price_date", "simulation_id")
                },
            )
        )

    @transactional
    def last_close(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> float | None:
        """O último fechamento da cota na série da partida até `until`, ou None sem vela."""
        return session.execute(
            select(StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id == simulation_id,
                StockPriceHistory.price_date <= until,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(1)
        ).scalar_one_or_none()

    @transactional
    def month_end_closes(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> dict[date, float]:
        """O último fechamento de cada mês da série da partida até `until`, pelo primeiro dia do mês."""
        rows = session.execute(
            select(StockPriceHistory.price_date, StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id == simulation_id,
                StockPriceHistory.price_date <= until,
            )
            .order_by(StockPriceHistory.price_date)
        ).all()
        return {day.replace(day=1): close for day, close in rows}

    @transactional
    def last_traded_close(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> float | None:
        """O fechamento do último pregão em que a cota negociou até `until`, ou None se nunca negociou."""
        return session.execute(
            select(StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id == simulation_id,
                StockPriceHistory.price_date <= until,
                StockPriceHistory.volume > 0,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(1)
        ).scalar_one_or_none()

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
