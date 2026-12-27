"""A persistência do que toda entidade-jogador tem: a linha em `ventures`, a série da cota, os
pregões, a oferta, as emissões, as recompras e os votos das assembleias.

Cada tipo grava e lê o subtipo dele no próprio repositório, que usa os ajudantes daqui para a
parte comum e mantém as duas linhas na mesma transação.
"""

import uuid
from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    ColumnElement,
    Select,
    Subquery,
    delete,
    func,
    literal_column,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import distinct_on, insert
from sqlalchemy.orm import InstrumentedAttribute, Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.candle import CandleDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.venture import (
    FundBuybackDTO,
    FundIssuanceDTO,
    VentureAssemblyDTO,
    VentureAssemblyVoteDTO,
    VentureDayDTO,
    VentureIssuanceRightDTO,
    VentureOfferSaleDTO,
    VentureTermsDTO,
)
from backend.core.enum import (
    AssetClass,
    DataOrigin,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundBuybackState,
    PlayerKind,
    VentureIssuanceKind,
)
from backend.core.models.models import (
    Players,
    Stock,
    StockPriceHistory,
    VentureAssemblies,
    VentureAssemblyVotes,
    VentureBuybacks,
    VentureDays,
    VentureIssuanceRights,
    VentureIssuances,
    VentureOfferSales,
    Ventures,
)
from backend.core.repository.player import add_account_player
from backend.core.repository.ticker_claim import claim_stock, letters_taken

# Colunas da linha de `ventures` que mudam depois de a entidade nascer
_MUTABLE = (
    "manager_player_id",
    "manager_since",
    "quotas",
    "maker_quotas",
    "maker_cash",
    "broken_on",
)
_COLUMNS = ("id", "stock_id", "founder_player_id", *_MUTABLE)


def add_venture(
    session: Session,
    *,
    simulation_id: int,
    kind: PlayerKind,
    stock: StockDTO,
    client_id: uuid.UUID,
    founder_player_id: int,
    manager_player_id: int,
    manager_since: date | None,
) -> Ventures:
    """Abre o jogador da entidade (sem usuário dono) e grava a entidade com zero cota."""
    player = add_account_player(session, simulation_id, kind, client_id)
    row = Ventures(
        id=player.id,
        simulation_id=simulation_id,
        kind=kind.value,
        stock_id=stock.id,
        founder_player_id=founder_player_id,
        manager_player_id=manager_player_id,
        manager_since=manager_since,
        quotas=Decimal(0),
        maker_quotas=Decimal(0),
        maker_cash=Decimal(0),
    )
    session.add(row)
    session.flush()
    return row


def update_ventures(session: Session, ventures: Sequence[VentureTermsDTO]) -> None:
    """Grava as colunas comuns que mudam: comando, cotas, formador e quebra."""
    session.execute(
        update(Ventures),
        [
            {
                "id": venture.id,
                **{column: getattr(venture, column) for column in _MUTABLE},
            }
            for venture in ventures
        ],
    )


def add_assembly(
    session: Session,
    venture_id: int,
    assembly: VentureAssemblyDTO,
    terms: frozenset[str] = frozenset(),
) -> VentureAssemblies:
    """Grava a parte comum da assembleia recém-convocada; `terms` são os campos que o tipo
    guarda na tabela dele."""
    values = assembly.model_dump(exclude={"id", *terms})
    values["status"] = assembly.status.value
    values["agenda"] = assembly.agenda.value
    row = VentureAssemblies(
        simulation_id=venture_simulation(session, venture_id),
        venture_id=venture_id,
        **values,
    )
    session.add(row)
    session.flush()
    return row


def update_assembly(session: Session, assembly: VentureAssemblyDTO) -> None:
    """Grava o que muda na assembleia: estado, datas e o placar."""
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


def assembly_values(row: VentureAssemblies) -> dict[str, Any]:
    """Os campos comuns do DTO da assembleia."""
    return {
        "id": row.id,
        "agenda": FundAssemblyAgenda(row.agenda),
        "convener_player_id": row.convener_player_id,
        "candidate_player_id": row.candidate_player_id,
        "previous_manager_player_id": row.previous_manager_player_id,
        "status": FundAssemblyStatus(row.status),
        "called_on": row.called_on,
        "started_on": row.started_on,
        "ends_on": row.ends_on,
        "closed_on": row.closed_on,
        "in_favor_quotas": row.in_favor_quotas,
        "against_quotas": row.against_quotas,
        "abstention_quotas": row.abstention_quotas,
    }


def select_ventures(
    subtype: type, subtype_id: InstrumentedAttribute[int], simulation_id: int
) -> Select:
    """As entidades de um tipo na partida, em ordem de criação: a linha comum, a do subtipo, a
    cota, a conta, a oferta de abertura e as cotas que ela vendeu (as colunas de
    `venture_values`, com o subtipo em segundo)."""
    sold = _sold(VentureOfferSales.simulation_id == simulation_id)
    return (
        select(
            Ventures,
            subtype,
            Stock,
            Players.client_id,
            VentureIssuances,
            func.coalesce(sold.c.sold, 0),
        )
        .join(subtype, subtype_id == Ventures.id)
        .join(Stock, Stock.id == Ventures.stock_id)
        .join(Players, Players.id == Ventures.id)
        .outerjoin(
            VentureIssuances,
            (VentureIssuances.venture_id == Ventures.id)
            & (VentureIssuances.kind == VentureIssuanceKind.OPENING.value),
        )
        .outerjoin(sold, sold.c.issuance_id == VentureIssuances.id)
        .where(Ventures.simulation_id == simulation_id)
        .order_by(Ventures.id)
    )


def venture_values(
    venture: Ventures,
    stock: StockDTO | Stock,
    client_id: uuid.UUID,
    offer: VentureIssuances | None = None,
    offer_sold: Decimal = Decimal(0),
) -> dict[str, Any]:
    """Os campos comuns do DTO da entidade: o ticker e o nome da cota (o nome mora na linha de
    `stock`) e os termos da oferta de abertura, que mora em `venture_issuances`."""
    return {
        "ticker": stock.ticker,
        "name": stock.name,
        "client_id": client_id,
        **{column: getattr(venture, column) for column in _COLUMNS},
        **_offer_terms(offer, offer_sold),
    }


def _offer_terms(offer: VentureIssuances | None, sold: Decimal) -> dict[str, Any]:
    """Os termos da oferta de abertura; o saldo à venda é o que as vendas não levaram enquanto ela está aberta."""
    if offer is None:
        return {
            "offer_id": None,
            "listed_on": None,
            "offer_quotas": None,
            "offer_price": None,
            "offer_closed_on": None,
            "offer_remaining": None,
        }
    left = offer.quotas - sold
    return {
        "offer_id": offer.id,
        "listed_on": offer.announced_on,
        "offer_quotas": offer.quotas,
        "offer_price": offer.price,
        "offer_closed_on": offer.closed_on,
        "offer_remaining": left if offer.closed_on is None and left > 0 else None,
    }


def _sold(*where: ColumnElement[bool]) -> Subquery:
    """As cotas vendidas por oferta: não são coluna, são a soma das vendas dela."""
    return (
        select(
            VentureOfferSales.issuance_id.label("issuance_id"),
            func.sum(VentureOfferSales.quotas).label("sold"),
        )
        .where(*where)
        .group_by(VentureOfferSales.issuance_id)
        .subquery()
    )


def _issuance_dto(row: VentureIssuances, sold: Decimal) -> FundIssuanceDTO:
    """A emissão com as cotas vendidas, que vêm da soma das vendas e não da linha."""
    if row.preference_ends_on is None:
        raise ValueError(
            "A oferta de abertura chega nos termos da entidade, sem preferência"
        )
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


def venture_simulation(session: Session, venture_id: int) -> int:
    """A partida da entidade: as linhas dela levam a mesma partida nas chaves compostas."""
    return session.execute(
        select(Ventures.simulation_id).where(Ventures.id == venture_id)
    ).scalar_one()


class VentureRepository:
    @transactional
    def last_removal(
        self,
        session: Session,
        simulation_id: int,
        kind: PlayerKind,
        player_id: int,
        *,
        replaced: bool = True,
    ) -> date | None:
        """O dia em que `player_id` perdeu a gestão de uma entidade do tipo na partida porque
        ela quebrou e, com `replaced`, também por assembleia: o mais recente."""
        of_kind = (Ventures.simulation_id == simulation_id, Ventures.kind == kind.value)
        deposed = None
        if replaced:
            deposed = session.execute(
                select(func.max(VentureAssemblies.closed_on))
                .join(Ventures, Ventures.id == VentureAssemblies.venture_id)
                .where(
                    *of_kind,
                    VentureAssemblies.previous_manager_player_id == player_id,
                    VentureAssemblies.status == FundAssemblyStatus.REPLACED.value,
                )
            ).scalar_one()
        broken = session.execute(
            select(func.max(Ventures.broken_on)).where(
                *of_kind, Ventures.manager_player_id == player_id
            )
        ).scalar_one()
        return max((day for day in (deposed, broken) if day), default=None)

    @transactional
    def claim_stock(
        self,
        session: Session,
        simulation_id: int,
        ticker: str,
        name: str,
        asset_class: AssetClass,
    ) -> StockDTO | None:
        """A linha de `stock` da cota de uma entidade da partida; None quando as letras são de um ativo."""
        return claim_stock(session, ticker, name, asset_class, simulation_id)

    @transactional
    def letters_taken(
        self,
        session: Session,
        ticker: str,
        asset_class: AssetClass,
        simulation_id: int | None = None,
    ) -> bool:
        """A conferência de `claim_stock` sem gravar: as quatro letras já são de um ativo do
        catálogo ou da partida. Sem `simulation_id` (a sala ainda não tem partida) vale só o
        catálogo."""
        return letters_taken(session, ticker, asset_class, simulation_id)

    @transactional
    def save_day(self, session: Session, venture_id: int, day: VentureDayDTO) -> None:
        """Grava o fechamento do pregão; refazer o dia troca a linha."""
        values = {"venture_id": venture_id, **day.model_dump()}
        session.execute(
            insert(VentureDays)
            .values(values)
            .on_conflict_do_update(
                index_elements=["venture_id", "day"],
                set_={
                    k: v for k, v in values.items() if k not in ("venture_id", "day")
                },
            )
        )

    @transactional
    def days(
        self, session: Session, venture_id: int, before: date, limit: int
    ) -> list[VentureDayDTO]:
        """Os últimos `limit` fechamentos antes de `before`, do mais antigo ao mais recente."""
        rows = session.execute(
            select(VentureDays)
            .where(VentureDays.venture_id == venture_id, VentureDays.day < before)
            .order_by(VentureDays.day.desc())
            .limit(limit)
        ).scalars()
        return [VentureDayDTO.model_validate(row) for row in reversed(list(rows))]

    @transactional
    def month_end_days(
        self, session: Session, venture_id: int, until: date
    ) -> list[VentureDayDTO]:
        """O último fechamento de cada mês antes de `until`, do mais antigo ao mais recente."""
        month = func.date_trunc(literal_column("'month'"), VentureDays.day)
        rows = session.scalars(
            select(VentureDays)
            .where(VentureDays.venture_id == venture_id, VentureDays.day < until)
            .ext(distinct_on(month))
            .order_by(month, VentureDays.day.desc())
        ).all()
        return [VentureDayDTO.model_validate(row) for row in rows]

    @transactional
    def days_of_portfolio(
        self,
        session: Session,
        player_id: int,
        before: date | None = None,
        last: int | None = None,
    ) -> list[VentureDayDTO]:
        """Os fechamentos da entidade dona da carteira, em ordem de data; com `last`, só os `last` mais recentes antes de `before`."""
        stmt = select(VentureDays).where(VentureDays.venture_id == player_id)
        if before is not None:
            stmt = stmt.where(VentureDays.day < before)
        if last is None:
            rows = session.scalars(stmt.order_by(VentureDays.day)).all()
        else:
            recent = stmt.order_by(VentureDays.day.desc()).limit(last)
            rows = list(reversed(session.scalars(recent).all()))
        return [VentureDayDTO.model_validate(row) for row in rows]

    @transactional
    def drop_days_from(self, session: Session, venture_id: int, day: date) -> None:
        """Apaga os fechamentos de `day` em diante: o dia refeito pela retomada recomeça limpo."""
        session.execute(
            delete(VentureDays).where(
                VentureDays.venture_id == venture_id, VentureDays.day >= day
            )
        )

    @transactional
    def record_offer_sale(
        self, session: Session, venture_id: int, sale: VentureOfferSaleDTO
    ) -> None:
        """Grava uma venda da oferta pública no momento em que acontece."""
        session.add(
            VentureOfferSales(
                simulation_id=venture_simulation(session, venture_id),
                venture_id=venture_id,
                **sale.model_dump(),
            )
        )

    @transactional
    def open_offer(
        self,
        session: Session,
        venture_id: int,
        *,
        listed_on: date,
        quotas: Decimal,
        price: Decimal,
        ends_on: date,
    ) -> int:
        """Grava a oferta pública de abertura, que lista a entidade; devolve o id dela."""
        row = VentureIssuances(
            simulation_id=venture_simulation(session, venture_id),
            venture_id=venture_id,
            kind=VentureIssuanceKind.OPENING.value,
            announced_on=listed_on,
            quotas=quotas,
            price=price,
            ends_on=ends_on,
        )
        session.add(row)
        session.flush()
        return row.id

    @transactional
    def close_offer(self, session: Session, offer_id: int, day: date) -> None:
        """Grava o dia em que a oferta de abertura fechou."""
        session.execute(
            update(VentureIssuances)
            .where(VentureIssuances.id == offer_id)
            .values(closed_on=day)
        )

    @transactional
    def offer_sales(
        self, session: Session, venture_id: int
    ) -> list[VentureOfferSaleDTO]:
        """As vendas da oferta pública de abertura, na ordem em que aconteceram."""
        rows = session.execute(
            select(VentureOfferSales)
            .join(
                VentureIssuances, VentureIssuances.id == VentureOfferSales.issuance_id
            )
            .where(
                VentureOfferSales.venture_id == venture_id,
                VentureIssuances.kind == VentureIssuanceKind.OPENING.value,
            )
            .order_by(VentureOfferSales.id)
        ).scalars()
        return [VentureOfferSaleDTO.model_validate(row) for row in rows]

    @transactional
    def issuance_sales(
        self, session: Session, issuance_id: int
    ) -> list[VentureOfferSaleDTO]:
        """As vendas de uma emissão (preferência e sobra), na ordem em que aconteceram."""
        rows = session.execute(
            select(VentureOfferSales)
            .where(VentureOfferSales.issuance_id == issuance_id)
            .order_by(VentureOfferSales.id)
        ).scalars()
        return [VentureOfferSaleDTO.model_validate(row) for row in rows]

    @transactional
    def drop_offer_sales_from(
        self, session: Session, venture_id: int, day: date
    ) -> None:
        """Apaga as vendas de `day` em diante: o dia refeito pela retomada recomeça limpo."""
        session.execute(
            delete(VentureOfferSales).where(
                VentureOfferSales.venture_id == venture_id, VentureOfferSales.day >= day
            )
        )

    @transactional
    def create_issuance(
        self,
        session: Session,
        venture_id: int,
        issuance: FundIssuanceDTO,
        rights: list[VentureIssuanceRightDTO],
    ) -> FundIssuanceDTO:
        """Grava o anúncio de uma emissão com o retrato dos direitos; devolve com o id."""
        # As cotas vendidas não são coluna: são a soma das vendas da emissão
        values = issuance.model_dump(exclude={"id", "sold"})
        row = VentureIssuances(
            simulation_id=venture_simulation(session, venture_id),
            venture_id=venture_id,
            kind=VentureIssuanceKind.FOLLOW_ON.value,
            **values,
        )
        session.add(row)
        session.flush()
        session.add_all(
            VentureIssuanceRights(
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
        rights: list[VentureIssuanceRightDTO],
    ) -> None:
        """Grava o que muda na emissão: o fechamento e o que cada jogador já comprou."""
        session.execute(
            update(VentureIssuances)
            .where(VentureIssuances.id == issuance.id)
            .values(closed_on=issuance.closed_on)
        )
        if rights:
            session.execute(
                update(VentureIssuanceRights),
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
    def issuances(self, session: Session, venture_id: int) -> list[FundIssuanceDTO]:
        """As emissões da entidade depois da abertura, da mais antiga à mais nova."""
        sold = _sold(VentureOfferSales.venture_id == venture_id)
        rows = session.execute(
            select(VentureIssuances, func.coalesce(sold.c.sold, 0))
            .outerjoin(sold, sold.c.issuance_id == VentureIssuances.id)
            .where(
                VentureIssuances.venture_id == venture_id,
                VentureIssuances.kind == VentureIssuanceKind.FOLLOW_ON.value,
            )
            .order_by(VentureIssuances.id)
        ).all()
        return [_issuance_dto(row, Decimal(total)) for row, total in rows]

    @transactional
    def issuance_rights(
        self, session: Session, issuance_id: int
    ) -> list[VentureIssuanceRightDTO]:
        """Os direitos de preferência de uma emissão, um por jogador."""
        rows = session.execute(
            select(VentureIssuanceRights)
            .where(VentureIssuanceRights.issuance_id == issuance_id)
            .order_by(VentureIssuanceRights.player_id)
        ).scalars()
        return [VentureIssuanceRightDTO.model_validate(row) for row in rows]

    @transactional
    def create_buyback(
        self, session: Session, venture_id: int, buyback: FundBuybackDTO
    ) -> FundBuybackDTO:
        """Grava a recompra aberta; devolve com o id."""
        values = buyback.model_dump(exclude={"id"})
        values["state"] = buyback.state.value
        row = VentureBuybacks(venture_id=venture_id, **values)
        session.add(row)
        session.flush()
        return FundBuybackDTO.model_validate(row)

    @transactional
    def save_buyback(self, session: Session, buyback: FundBuybackDTO) -> None:
        """Grava o andamento da recompra: cotas compradas, valor pago e estado."""
        session.execute(
            update(VentureBuybacks)
            .where(VentureBuybacks.id == buyback.id)
            .values(
                bought=buyback.bought,
                paid=buyback.paid,
                state=buyback.state.value,
            )
        )

    @transactional
    def buybacks(self, session: Session, venture_id: int) -> list[FundBuybackDTO]:
        """As recompras da entidade, da mais antiga à mais nova."""
        rows = session.execute(
            select(VentureBuybacks)
            .where(VentureBuybacks.venture_id == venture_id)
            .order_by(VentureBuybacks.id)
        ).scalars()
        return [FundBuybackDTO.model_validate(row) for row in rows]

    @transactional
    def cancel_open_buybacks(self, session: Session, venture_id: int) -> None:
        """A retomada da partida desfaz as ordens abertas: a recompra em aberto fica cancelada."""
        session.execute(
            update(VentureBuybacks)
            .where(
                VentureBuybacks.venture_id == venture_id,
                VentureBuybacks.state == FundBuybackState.OPEN.value,
            )
            .values(state=FundBuybackState.CANCELED.value)
        )

    @transactional
    def save_assembly_vote(
        self, session: Session, assembly_id: int, vote: VentureAssemblyVoteDTO
    ) -> None:
        """Grava o voto do cotista; votar de novo troca o voto."""
        simulation_id = session.execute(
            select(VentureAssemblies.simulation_id).where(
                VentureAssemblies.id == assembly_id
            )
        ).scalar_one()
        values = {
            "simulation_id": simulation_id,
            "assembly_id": assembly_id,
            **vote.model_dump(),
        }
        session.execute(
            insert(VentureAssemblyVotes)
            .values(values)
            .on_conflict_do_update(
                index_elements=["assembly_id", "player_id"],
                set_={"in_favor": vote.in_favor, "voted_on": vote.voted_on},
            )
        )

    @transactional
    def assembly_votes(
        self, session: Session, assembly_id: int
    ) -> list[VentureAssemblyVoteDTO]:
        """Os votos de uma assembleia, um por cotista."""
        rows = session.execute(
            select(VentureAssemblyVotes)
            .where(VentureAssemblyVotes.assembly_id == assembly_id)
            .order_by(VentureAssemblyVotes.player_id)
        ).scalars()
        return [VentureAssemblyVoteDTO.model_validate(row) for row in rows]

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

    # A cota nasce com a partida e só existe nas linhas dela: a leitura filtra
    # `simulation_id` direto, sem passar pelo futuro gerado (banco ou memória)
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
    def closes(
        self,
        session: Session,
        simulation_id: int,
        stock_id: int,
        until: date,
        limit: int,
    ) -> list[float]:
        """Os últimos `limit` fechamentos da cota na série da partida até `until`, do mais antigo ao mais novo."""
        closes = session.execute(
            select(StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id == simulation_id,
                StockPriceHistory.price_date <= until,
            )
            .order_by(StockPriceHistory.price_date.desc())
            .limit(limit)
        ).scalars()
        return list(closes)[::-1]

    @transactional
    def month_end_closes(
        self, session: Session, simulation_id: int, stock_id: int, until: date
    ) -> dict[date, float]:
        """O último fechamento de cada mês da série da partida até `until`, pelo primeiro dia do mês."""
        month = func.date_trunc(literal_column("'month'"), StockPriceHistory.price_date)
        rows = session.execute(
            select(StockPriceHistory.price_date, StockPriceHistory.close)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.simulation_id == simulation_id,
                StockPriceHistory.price_date <= until,
            )
            .ext(distinct_on(month))
            .order_by(month, StockPriceHistory.price_date.desc())
        ).all()
        return {day.replace(day=1): close for day, close in rows}
