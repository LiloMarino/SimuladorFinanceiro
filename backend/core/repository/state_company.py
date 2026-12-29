from datetime import date
from decimal import Decimal

from sqlalchemy import cast, delete, func, insert, literal, or_, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.state_company import (
    StateCompanyDTO,
    StateCompanyMonthDTO,
    StateOwnedStockDTO,
    StateOwnedStockRequest,
)
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    EquityEventType,
    PlayerKind,
    StateCompanyOrigin,
    StateCompanySize,
    StateCompanyStatus,
    StateLever,
)
from backend.core.models.models import (
    EventEquity,
    Players,
    StateCompanies,
    StateCompanyMonths,
    StateOfferReservations,
    StateOwnedStocks,
    Stock,
)
from backend.core.repository.stock_scope import catalog_only, visible_in
from backend.core.repository.ticker_claim import claim_stock, letters_taken


def _mark_dto(mark: StateOwnedStocks, ticker: str) -> StateOwnedStockDTO:
    return StateOwnedStockDTO(
        ticker=ticker,
        government_share=mark.government_share,
        shares=mark.shares,
        lever=StateLever(mark.lever) if mark.lever else None,
    )


def _company_dto(company: StateCompanies, ticker: str) -> StateCompanyDTO:
    return StateCompanyDTO(
        id=company.id,
        stock_id=company.stock_id,
        ticker=ticker,
        origin=StateCompanyOrigin(company.origin),
        government_share=company.government_share,
        shares=company.shares,
        lever=StateLever(company.lever) if company.lever else None,
        size=StateCompanySize(company.size) if company.size else None,
        invested=company.invested,
        mean_return=company.mean_return,
        seed=company.seed,
        status=StateCompanyStatus(company.status),
        founded_on=company.founded_on,
        offer_opened_on=company.offer_opened_on,
        privatized_on=company.privatized_on,
        proceeds=company.proceeds,
    )


class StateCompanyRepository:
    @transactional
    def mark(
        self, session: Session, ticker: str, request: StateOwnedStockRequest
    ) -> StateOwnedStockDTO | None:
        """Marca (ou remarca) o ativo da base como estatal; None quando o código não existe."""
        stock_id = session.execute(
            select(Stock.id).where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        if stock_id is None:
            return None
        values = {
            "government_share": request.government_share,
            "shares": request.shares,
            "lever": request.lever.value if request.lever else None,
        }
        session.execute(
            pg_insert(StateOwnedStocks)
            .values(stock_id=stock_id, **values)
            .on_conflict_do_update(index_elements=["stock_id"], set_=values)
        )
        return StateOwnedStockDTO(ticker=ticker, **request.model_dump())

    @transactional
    def unmark(self, session: Session, ticker: str) -> bool:
        """Tira a marcação; False quando o código não existe ou não estava marcado."""
        removed = session.execute(
            delete(StateOwnedStocks)
            .where(
                StateOwnedStocks.stock_id.in_(
                    select(Stock.id).where(Stock.ticker == ticker, catalog_only())
                )
            )
            .returning(StateOwnedStocks.stock_id)
        ).all()
        return len(removed) > 0

    @transactional
    def get_mark(self, session: Session, ticker: str) -> StateOwnedStockDTO | None:
        """A marcação do código, ou None quando ele não é estatal na base."""
        mark = session.execute(
            select(StateOwnedStocks)
            .join(Stock, Stock.id == StateOwnedStocks.stock_id)
            .where(Stock.ticker == ticker, catalog_only())
        ).scalar_one_or_none()
        return _mark_dto(mark, ticker) if mark else None

    @transactional
    def marks(self, session: Session) -> list[StateOwnedStockDTO]:
        """Todas as marcações da base, em ordem de ticker."""
        rows = session.execute(
            select(StateOwnedStocks, Stock.ticker)
            .join(Stock, Stock.id == StateOwnedStocks.stock_id)
            .order_by(Stock.ticker)
        ).all()
        return [_mark_dto(mark, ticker) for mark, ticker in rows]

    @transactional
    def copy_marks(self, session: Session, simulation_id: int) -> int:
        """Abre as estatais importadas da partida a partir das marcações da base; devolve quantas."""
        marks = select(
            literal(simulation_id),
            StateOwnedStocks.stock_id,
            cast(
                literal(StateCompanyOrigin.IMPORTED.value), StateCompanies.origin.type
            ),
            cast(literal(StateCompanyStatus.ACTIVE.value), StateCompanies.status.type),
            StateOwnedStocks.government_share,
            StateOwnedStocks.shares,
            StateOwnedStocks.lever,
        )
        opened = session.execute(
            insert(StateCompanies)
            .from_select(
                [
                    "simulation_id",
                    "stock_id",
                    "origin",
                    "status",
                    "government_share",
                    "shares",
                    "lever",
                ],
                marks,
            )
            .returning(StateCompanies.id)
        ).all()
        return len(opened)

    @transactional
    def of_simulation(
        self, session: Session, simulation_id: int
    ) -> list[StateCompanyDTO]:
        """As estatais da partida, em ordem de criação."""
        rows = session.execute(
            select(StateCompanies, Stock.ticker)
            .join(Stock, Stock.id == StateCompanies.stock_id)
            .where(StateCompanies.simulation_id == simulation_id)
            .order_by(StateCompanies.id)
        ).all()
        return [_company_dto(company, ticker) for company, ticker in rows]

    @transactional
    def claim_stock(
        self, session: Session, simulation_id: int, ticker: str, name: str
    ) -> StockDTO | None:
        """A linha de `stock` da ação de uma estatal fundada na partida; None quando as letras são de outro ativo."""
        return claim_stock(session, ticker, name, AssetClass.STOCK, simulation_id)

    @transactional
    def letters_taken(self, session: Session, simulation_id: int, ticker: str) -> bool:
        """A conferência de `claim_stock` sem gravar."""
        return letters_taken(session, ticker, AssetClass.STOCK, simulation_id)

    @transactional
    def taken_among(
        self,
        session: Session,
        simulation_id: int,
        letters: set[str],
        names: set[str],
    ) -> tuple[set[str], set[str]]:
        """
        Das quatro letras e dos nomes (em minúsculas) pedidos, os que já são de um ativo do
        catálogo ou da partida: as letras são as mesmas de `letters_taken`.
        """
        prefix = func.substr(Stock.ticker, 1, 4)
        rows = session.execute(
            select(prefix, func.lower(Stock.name)).where(
                visible_in(simulation_id),
                or_(prefix.in_(letters), func.lower(Stock.name).in_(names)),
            )
        ).all()
        return (
            {row[0] for row in rows if row[0] in letters},
            {row[1] for row in rows if row[1] in names},
        )

    @transactional
    def insert_founded(
        self,
        session: Session,
        *,
        simulation_id: int,
        stock_id: int,
        ticker: str,
        government_share: Decimal,
        shares: int,
        lever: StateLever | None,
        size: StateCompanySize,
        invested: Decimal,
        mean_return: Decimal,
        seed: int,
        founded_on: date,
    ) -> StateCompanyDTO:
        """Abre a estatal fundada da partida, ativa."""
        company = StateCompanies(
            simulation_id=simulation_id,
            stock_id=stock_id,
            origin=StateCompanyOrigin.FOUNDED.value,
            government_share=government_share,
            shares=shares,
            lever=lever.value if lever else None,
            size=size.value,
            invested=invested,
            mean_return=mean_return,
            seed=seed,
            status=StateCompanyStatus.ACTIVE.value,
            founded_on=founded_on,
        )
        session.add(company)
        session.flush()
        return _company_dto(company, ticker)

    @transactional
    def open_offer(self, session: Session, company_id: int, day: date) -> None:
        """A estatal passa a oferta de privatização, aberta no dia."""
        session.execute(
            update(StateCompanies)
            .where(StateCompanies.id == company_id)
            .values(status=StateCompanyStatus.PRIVATIZING.value, offer_opened_on=day)
        )

    @transactional
    def mark_privatized(
        self,
        session: Session,
        company_id: int,
        day: date,
        proceeds: Decimal,
    ) -> None:
        """A oferta fechou: a estatal passa a privatizada no dia, com o que o governo recebeu."""
        session.execute(
            update(StateCompanies)
            .where(StateCompanies.id == company_id)
            .values(
                status=StateCompanyStatus.PRIVATIZED.value,
                privatized_on=day,
                proceeds=proceeds,
            )
        )

    @transactional
    def save_reservation(
        self,
        session: Session,
        company_id: int,
        player_id: int,
        quantity: Decimal,
        day: date,
    ) -> None:
        """Grava (ou troca) o pedido da conta na oferta; a conta tem um pedido só por oferta."""
        values = {"quantity": quantity, "reserved_on": day}
        simulation_id = session.execute(
            select(StateCompanies.simulation_id).where(StateCompanies.id == company_id)
        ).scalar_one()
        session.execute(
            pg_insert(StateOfferReservations)
            .values(
                simulation_id=simulation_id,
                state_company_id=company_id,
                player_id=player_id,
                **values,
            )
            .on_conflict_do_update(
                index_elements=["state_company_id", "player_id"], set_=values
            )
        )

    @transactional
    def reservations_of(
        self, session: Session, company_id: int
    ) -> dict[int, tuple[Decimal, date]]:
        """Os pedidos da oferta, por carteira, em ordem de carteira: a quantidade digitada e o dia dela."""
        rows = session.execute(
            select(
                StateOfferReservations.player_id,
                StateOfferReservations.quantity,
                StateOfferReservations.reserved_on,
            )
            .where(StateOfferReservations.state_company_id == company_id)
            .order_by(StateOfferReservations.player_id)
        ).all()
        return {player_id: (quantity, day) for player_id, quantity, day in rows}

    @transactional
    def shares_held(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> Decimal:
        """As ações da empresa que as carteiras da partida têm até o dia: compras menos vendas."""
        rows = session.execute(
            select(EventEquity.event_type, func.sum(EventEquity.quantity))
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.stock_id == stock_id,
                EventEquity.event_date <= until,
            )
            .group_by(EventEquity.event_type)
        ).all()
        return sum(
            (EquityEventType(kind).quantity_sign * total for kind, total in rows),
            Decimal(0),
        )

    @transactional
    def shares_by_player(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> list[tuple[int, PlayerKind, Decimal]]:
        """As ações da empresa em cada jogador da partida até o dia: (jogador, tipo, saldo)."""
        rows = session.execute(
            select(
                EventEquity.player_id,
                Players.kind,
                EventEquity.event_type,
                func.sum(EventEquity.quantity),
            )
            .join(Players, Players.id == EventEquity.player_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.stock_id == stock_id,
                EventEquity.event_date <= until,
            )
            .group_by(EventEquity.player_id, Players.kind, EventEquity.event_type)
            .order_by(EventEquity.player_id)
        ).all()
        held: dict[int, tuple[PlayerKind, Decimal]] = {}
        for player_id, kind, event_type, total in rows:
            _, balance = held.get(player_id, (PlayerKind(kind), Decimal(0)))
            held[player_id] = (
                PlayerKind(kind),
                balance + EquityEventType(event_type).quantity_sign * total,
            )
        return [(pid, kind, balance) for pid, (kind, balance) in held.items()]

    @transactional
    def save_month(self, session: Session, month: StateCompanyMonthDTO) -> None:
        """Grava (ou regrava) o mês da estatal."""
        values = {
            "fair_value": month.fair_value,
            "profit": month.profit,
            "treasury_dividend": month.treasury_dividend,
        }
        session.execute(
            pg_insert(StateCompanyMonths)
            .values(
                state_company_id=month.state_company_id, month=month.month, **values
            )
            .on_conflict_do_update(
                index_elements=["state_company_id", "month"], set_=values
            )
        )

    @transactional
    def month_bounds(
        self, session: Session, company_id: int
    ) -> tuple[date, date] | None:
        """O primeiro e o último mês gravados da estatal; None enquanto nenhum mês fechou."""
        first, last = session.execute(
            select(
                func.min(StateCompanyMonths.month), func.max(StateCompanyMonths.month)
            ).where(StateCompanyMonths.state_company_id == company_id)
        ).one()
        return (first, last) if first else None

    @transactional
    def months_of(
        self,
        session: Session,
        company_id: int,
        since: date | None = None,
        until: date | None = None,
    ) -> list[StateCompanyMonthDTO]:
        """Os meses gravados da estatal entre `since` e `until`, do mais antigo ao mais novo."""
        query = select(StateCompanyMonths).where(
            StateCompanyMonths.state_company_id == company_id
        )
        if since is not None:
            query = query.where(StateCompanyMonths.month >= since)
        if until is not None:
            query = query.where(StateCompanyMonths.month <= until)
        rows = session.execute(query.order_by(StateCompanyMonths.month)).scalars()
        return [
            StateCompanyMonthDTO(
                state_company_id=row.state_company_id,
                month=row.month,
                fair_value=row.fair_value,
                profit=row.profit,
                treasury_dividend=row.treasury_dividend,
            )
            for row in rows
        ]
