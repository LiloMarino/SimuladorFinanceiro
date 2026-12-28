"""As debêntures na mesa de renda fixa dos bots."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CreditGrade, PlayerKind
from backend.core.utils import required
from backend.features.debentures.rules import (
    BOT_ISSUANCE_SHARE,
    BOT_WALLET_SHARE,
    BOT_WORST_GRADE,
    GRADES,
    MIN_AMOUNT,
)

if TYPE_CHECKING:
    from backend.features.debentures.book import DebentureBook
    from backend.features.simulation.simulation_engine import SimulationEngine


def _accepted(grade: CreditGrade) -> bool:
    return GRADES.index(grade) <= GRADES.index(BOT_WORST_GRADE)


@dataclass
class _Session:
    """O que os bots têm em debêntures, contado uma vez por pregão e atualizado a cada
    compra."""

    day: date
    # O preço do dia do que cada bot tem em debêntures, por conta
    held: dict[UUID, Decimal] = field(default_factory=dict)
    # O que os bots somados aplicaram em cada emissão, pelo id do título
    bought: dict[UUID, Decimal] = field(default_factory=dict)


class DebentureShelf:
    """Só nota BBB ou melhor; os bots somados até a fatia deles na emissão e cada um até a
    fatia do patrimônio dele em debêntures."""

    minimum = MIN_AMOUNT
    sells_any_day = True

    def __init__(
        self,
        book: DebentureBook,
        engine: SimulationEngine,
        participants: Callable[[], list[PlayerDTO]],
    ) -> None:
        self._book = book
        self._engine = engine
        self._participants = participants
        self._session: _Session | None = None

    def titles(self) -> list[FixedIncomeAssetDTO]:
        return [
            issuance.asset
            for issuance in self._book.offers()
            if _accepted(self._book.current_grade(issuance))
        ]

    def room(self, client_id: UUID, title: FixedIncomeAssetDTO) -> Decimal:
        issuance = required(self._book.find(title.asset_uuid))
        if self._book.refusal(client_id, issuance):
            return Decimal(0)
        session = self._count()
        engine = self._engine
        debt = engine.credit_book.debt(client_id, engine.current_date)
        return max(
            Decimal(0),
            min(
                BOT_WALLET_SHARE * engine.networth(client_id, debt)
                - session.held.get(client_id, Decimal(0)),
                BOT_ISSUANCE_SHARE * issuance.volume
                - session.bought.get(title.asset_uuid, Decimal(0)),
                self._book.available(issuance),
            ),
        )

    def record(
        self, client_id: UUID, title: FixedIncomeAssetDTO, amount: Decimal
    ) -> None:
        session = self._count()
        key = title.asset_uuid
        session.held[client_id] = session.held.get(client_id, Decimal(0)) + amount
        session.bought[key] = session.bought.get(key, Decimal(0)) + amount

    def exits(self, client_id: UUID) -> Mapping[str, str]:
        """As debêntures da conta cuja nota de hoje passou da pior que o bot aceita."""
        exits: dict[str, str] = {}
        for asset_uuid in self._engine.fixed_broker.get_fixed_positions(client_id):
            issuance = self._book.find(asset_uuid)
            if issuance is None:
                continue
            grade = self._book.current_grade(issuance)
            if not _accepted(grade):
                issuer = self._book.issuer_of_title(issuance)
                exits[str(asset_uuid)] = (
                    f"A nota de {issuer.ticker or issuer.name} caiu para {grade.value}, abaixo de "
                    f"{BOT_WORST_GRADE.value}"
                )
        return exits

    def _count(self) -> _Session:
        today = self._engine.current_date
        if self._session is not None and self._session.day == today:
            return self._session
        session = _Session(today)
        quotes = self._engine.fixed_quotes()
        for player in self._participants():
            if player.kind != PlayerKind.BOT:
                continue
            positions = self._engine.fixed_broker.get_fixed_positions(player.client_id)
            for asset_uuid, position in positions.items():
                if self._book.find(asset_uuid) is None:
                    continue
                client_id = player.client_id
                session.held[client_id] = session.held.get(
                    client_id, Decimal(0)
                ) + position.market_value(today, quotes)
                session.bought[asset_uuid] = (
                    session.bought.get(asset_uuid, Decimal(0)) + position.total_applied
                )
        self._session = session
        return session
