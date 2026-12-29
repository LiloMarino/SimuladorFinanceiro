"""A página Ofertas públicas: as vendas de cotas e de ações novas das entidades dos jogadores,
lidas do que gestora, banco e empresa têm em comum."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Any

from backend.core import repository
from backend.core.dto.fund import FundDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    OfferIssuerKind,
    VentureClosedOfferDTO,
    VentureOffersDTO,
    VentureOpenOfferDTO,
    VenturePreferenceOfferDTO,
)
from backend.core.enum import AssetClass
from backend.core.utils import next_business_day
from backend.features.market_maker.sessions import window_session
from backend.features.ventures.issuance import LEFTOVER_SESSIONS, PREFERENCE_SESSIONS
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.offer import (
    OFFER_SESSIONS,
    offer_ends_on,
    offer_session,
    offer_totals,
)
from backend.features.ventures.venture import Venture

_ISSUER_KINDS: dict[AssetClass, OfferIssuerKind] = {
    AssetClass.FUND: "fund",
    AssetClass.BANK: "bank",
    AssetClass.COMPANY: "company",
}


def _preference_left(venture: Venture, player_id: int, today: date) -> Decimal:
    """O direito de preferência que o jogador ainda pode usar hoje; zero fora da preferência."""
    right = venture.issuance_rights.get(player_id)
    if right is None or venture.issuance_phase(today) != "preference":
        return Decimal(0)
    return right.rights - right.bought


def _open_left(venture: Venture, today: date) -> Decimal:
    """O que a venda aberta a todos ainda tem hoje: a sobra da emissão ou a oferta de abertura;
    zero sem venda aberta."""
    issuance = venture.issuance
    if issuance is not None:
        if venture.issuance_phase(today) != "leftover":
            return Decimal(0)
        return issuance.quotas - issuance.sold
    listed_on = venture.terms.listed_on
    if listed_on is None or today > offer_ends_on(listed_on):
        return Decimal(0)
    return venture.account.offer_remaining or Decimal(0)


def count_offers(
    markets: Sequence[VentureMarket[Any]], viewer: PlayerDTO, today: date
) -> int:
    """O número do menu: as vendas abertas com o que comprar e as preferências que o jogador
    ainda pode usar. Sai todo da memória: o menu o recebe a cada pregão."""
    return sum(
        (_open_left(venture, today) > 0)
        + (_preference_left(venture, viewer.id, today) > 0)
        for market in markets
        for venture in market.ventures.values()
    )


class VentureOffersBuilder:
    """A preferência de quem consulta, a venda aberta a qualquer investidor e o histórico do
    que já encerrou.

    A oferta de abertura segue na lista de abertas até o último pregão dela, mesmo esgotada:
    o que o pregão não vendeu é o que encerra por prazo e vai ao histórico.
    """

    def __init__(self, markets: Sequence[VentureMarket[Any]], today: date) -> None:
        self._markets = markets
        self._today = today

    def build(self, viewer: PlayerDTO) -> VentureOffersDTO:
        preference: list[VenturePreferenceOfferDTO] = []
        opened: list[VentureOpenOfferDTO] = []
        closed: list[VentureClosedOfferDTO] = []
        # Cada entidade contribui com o que tem de aberto e com o histórico das vendas que encerrou
        for market in self._markets:
            kind = _ISSUER_KINDS[market.rules.asset_class]
            nicknames = {p.id: p.nickname for p in market.participants()}
            for venture in market.ventures.values():
                preference.extend(self._preference(kind, venture, viewer))
                opened.extend(self._open(kind, venture, nicknames))
                closed.extend(
                    self._closed(
                        kind,
                        venture,
                        market.price(venture),
                        hide_initial=self._open_initial_terms(venture) is not None,
                    )
                )
        preference.sort(key=lambda item: (item.preference_ends_on, item.ticker))
        opened.sort(key=lambda item: (item.ends_on, item.name))
        closed.sort(key=lambda item: (item.closed_on, item.ticker), reverse=True)
        return VentureOffersDTO(preference=preference, open=opened, closed=closed)

    def _preference(
        self, kind: OfferIssuerKind, venture: Venture, viewer: PlayerDTO
    ) -> list[VenturePreferenceOfferDTO]:
        """A preferência de `viewer` na emissão em andamento, enquanto ainda tem direito a usar."""
        issuance = venture.issuance
        left = _preference_left(venture, viewer.id, self._today)
        if issuance is None or left <= 0:
            return []
        session = window_session(
            issuance.announced_on, self._today, PREFERENCE_SESSIONS
        )
        return [
            VenturePreferenceOfferDTO(
                issuer_kind=kind,
                issuer_id=venture.terms.id,
                ticker=venture.ticker,
                name=venture.terms.name,
                issuance_quotas=issuance.quotas,
                price=issuance.price,
                my_rights=venture.issuance_rights[viewer.id].rights,
                my_left=left,
                holders_bought=issuance.sold,
                preference_ends_on=issuance.preference_ends_on,
                sessions_left=PREFERENCE_SESSIONS - session + 1,
                leftover_sessions=LEFTOVER_SESSIONS,
            )
        ]

    def _initial_sold(self, venture: Venture) -> Decimal:
        """O que a oferta de abertura vendeu, somado das vendas gravadas."""
        return offer_totals(repository.venture.offer_sales(venture.terms.id)).sold

    def _open_initial_terms(
        self, venture: Venture
    ) -> tuple[date, Decimal, Decimal] | None:
        """O dia de abertura, o tamanho e o preço da oferta de abertura que aparece entre as
        abertas: em venda, ou esgotada dentro do prazo dela; nulo fora disso."""
        terms = venture.terms
        listed_on, quotas, price = (
            terms.listed_on,
            terms.offer_quotas,
            terms.offer_price,
        )
        if (
            venture.issuance is not None
            or listed_on is None
            or quotas is None
            or price is None
            or self._today > offer_ends_on(listed_on)
        ):
            return None
        selling = venture.account.offer_remaining is not None
        sold_out = (
            not selling
            and terms.offer_closed_on is not None
            and self._initial_sold(venture) >= quotas
        )
        return (listed_on, quotas, price) if selling or sold_out else None

    def _open(
        self, kind: OfferIssuerKind, venture: Venture, nicknames: dict[int, str]
    ) -> list[VentureOpenOfferDTO]:
        """A venda aberta a todos: a oferta de abertura ou a sobra da emissão."""
        terms = venture.terms
        manager = nicknames.get(terms.manager_player_id)
        # Só a gestora cobra taxas de quem compra a cota
        management_fee = performance_fee = None
        if isinstance(terms, FundDTO):
            management_fee = terms.management_fee
            performance_fee = terms.performance_fee
        issuance = venture.issuance
        if issuance is not None:
            if venture.issuance_phase(self._today) != "leftover":
                return []
            start = next_business_day(issuance.preference_ends_on)
            session = window_session(start, self._today, LEFTOVER_SESSIONS)
            sales = repository.venture.issuance_sales(issuance.id)
            bought = sum(
                (
                    sale.quotas
                    for sale in sales
                    if sale.day <= issuance.preference_ends_on
                ),
                Decimal(0),
            )
            return [
                VentureOpenOfferDTO(
                    issuer_kind=kind,
                    issuer_id=terms.id,
                    ticker=venture.ticker,
                    name=terms.name,
                    manager_nickname=manager,
                    kind="leftover",
                    price=issuance.price,
                    quotas=issuance.quotas,
                    remaining=issuance.quotas - issuance.sold,
                    session=None,
                    ends_on=issuance.ends_on,
                    sessions_left=LEFTOVER_SESSIONS - session,
                    management_fee=management_fee,
                    performance_fee=performance_fee,
                    preference_ends_on=issuance.preference_ends_on,
                    preference_bought=bought,
                )
            ]
        initial = self._open_initial_terms(venture)
        if initial is None:
            return []
        listed_on, quotas, price = initial
        session = offer_session(listed_on, self._today)
        return [
            VentureOpenOfferDTO(
                issuer_kind=kind,
                issuer_id=terms.id,
                ticker=venture.ticker,
                name=terms.name,
                manager_nickname=manager,
                kind="initial",
                price=price,
                quotas=quotas,
                remaining=venture.account.offer_remaining or Decimal(0),
                session=session,
                ends_on=offer_ends_on(listed_on),
                sessions_left=OFFER_SESSIONS - session,
                management_fee=management_fee,
                performance_fee=performance_fee,
                preference_ends_on=None,
                preference_bought=None,
            )
        ]

    def _closed(
        self,
        kind: OfferIssuerKind,
        venture: Venture,
        market_price: Decimal | None,
        *,
        hide_initial: bool,
    ) -> list[VentureClosedOfferDTO]:
        """O histórico da entidade: a oferta de abertura e cada emissão encerradas."""
        terms = venture.terms
        found: list[VentureClosedOfferDTO] = []
        if (
            not hide_initial
            and terms.offer_closed_on is not None
            and terms.offer_quotas is not None
            and terms.offer_price is not None
        ):
            found.append(
                VentureClosedOfferDTO(
                    issuer_kind=kind,
                    issuer_id=terms.id,
                    ticker=venture.ticker,
                    name=terms.name,
                    kind="initial",
                    price=terms.offer_price,
                    quotas=terms.offer_quotas,
                    sold=self._initial_sold(venture),
                    closed_on=terms.offer_closed_on,
                    market_price=market_price,
                )
            )
        for issuance in repository.venture.issuances(terms.id):
            if issuance.closed_on is None:
                continue
            found.append(
                VentureClosedOfferDTO(
                    issuer_kind=kind,
                    issuer_id=terms.id,
                    ticker=venture.ticker,
                    name=terms.name,
                    kind="issuance",
                    price=issuance.price,
                    quotas=issuance.quotas,
                    sold=issuance.sold,
                    closed_on=issuance.closed_on,
                    market_price=market_price,
                )
            )
        return found
