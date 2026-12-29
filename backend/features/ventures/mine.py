"""Os negócios que o jogador comanda e o que ele ainda pode fundar, para o menu."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    FoundingOptionDTO,
    FoundingStatus,
    MyVentureDTO,
    MyVentureRole,
    MyVenturesDTO,
    OfferIssuerKind,
)

if TYPE_CHECKING:
    from backend.features.banks.book import BankBook
    from backend.features.companies.book import CompanyBook
    from backend.features.funds.fund_book import FundBook
    from backend.features.ventures.market import VentureMarket


class MyVentures:
    """O resumo de cada jogador, lido da memória: o menu o recebe a cada pregão.

    O prazo de quem perdeu um negócio vem do banco de dados e fica guardado enquanto o comando
    das entidades for o mesmo: toda perda troca quem comanda ou encerra a entidade, e o número
    de encerradas só cresce.
    """

    def __init__(self) -> None:
        self._command: tuple = ()
        self._bans: dict[tuple[OfferIssuerKind, int], date | None] = {}

    def forget_bans(self) -> None:
        """Um prazo foi encerrado sem o comando mudar."""
        self._bans.clear()

    def build(
        self,
        funds: FundBook | None,
        banks: BankBook | None,
        companies: CompanyBook | None,
        player: PlayerDTO,
        today: date,
    ) -> MyVenturesDTO:
        books: list[tuple[OfferIssuerKind, FundBook | BankBook | CompanyBook]] = []
        if funds is not None:
            books.append(("fund", funds))
        if banks is not None:
            books.append(("bank", banks))
        if companies is not None:
            books.append(("company", companies))
        self._drop_stale_bans([(kind, book.market) for kind, book in books])

        ventures: list[MyVentureDTO] = []
        founding: list[FoundingOptionDTO] = []
        if funds is not None:
            held = funds.held_by(player.id)
            ventures += [_row("fund", fund, "manager") for fund in held]
            ventures += [
                _row("fund", fund, "comanager")
                for fund in funds.operated_by(player.id)
                if fund not in held
            ]
        if banks is not None:
            ventures += _run_by("bank", banks.market, player.id)
        if companies is not None:
            ventures += _run_by("company", companies.market, player.id)

        # Quem perdeu a partida na aquisição hostil só assiste
        if funds is not None and player.id in funds.eliminated:
            return MyVenturesDTO(ventures=ventures, founding=[])

        owned = {row.kind for row in ventures if row.role == "manager"}
        for kind, book in books:
            blocked_until = self._blocked_until(kind, book.market, player.id, today)
            status: FoundingStatus = "open"
            if kind in owned:
                status, blocked_until = "owned", None
            elif blocked_until is not None:
                status = "blocked"
            minimum = Decimal(0)
            if kind == "bank" and banks is not None:
                minimum = banks.minimum_capital
            elif kind == "company" and companies is not None:
                minimum = companies.minimum_capital
            founding.append(
                FoundingOptionDTO(
                    kind=kind,
                    status=status,
                    blocked_until=blocked_until,
                    minimum_capital=minimum,
                )
            )
        return MyVenturesDTO(ventures=ventures, founding=founding)

    def _drop_stale_bans(
        self, markets: list[tuple[OfferIssuerKind, VentureMarket[Any]]]
    ) -> None:
        command = tuple(
            (
                kind,
                len(market.closed),
                tuple(
                    (venture.terms.id, venture.terms.manager_player_id)
                    for venture in market.ventures.values()
                ),
            )
            for kind, market in markets
        )
        if command != self._command:
            self._command = command
            self._bans.clear()

    def _blocked_until(
        self,
        kind: OfferIssuerKind,
        market: VentureMarket[Any],
        player_id: int,
        today: date,
    ) -> date | None:
        key = (kind, player_id)
        if key not in self._bans:
            self._bans[key] = market.founding.blocked_until(player_id, today)
        until = self._bans[key]
        return until if until is not None and today < until else None


def _row(kind: OfferIssuerKind, venture: Any, role: MyVentureRole) -> MyVentureDTO:
    return MyVentureDTO(
        kind=kind, id=venture.terms.id, name=venture.terms.name, role=role
    )


def _run_by(
    kind: OfferIssuerKind, market: VentureMarket[Any], player_id: int
) -> list[MyVentureDTO]:
    return [
        _row(kind, venture, "manager")
        for venture in market.ventures.values()
        if venture.terms.manager_player_id == player_id
    ]
