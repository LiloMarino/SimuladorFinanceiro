"""A emissão de cotas novas: a preferência dos cotistas, a sobra aberta a todos e a compra
do formador no último pregão."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_FLOOR, Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    FundIssuanceDTO,
    VentureIssuanceRightDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import FundAssemblyAgenda, PlayerKind
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.utils import format_quantity, next_business_day
from backend.features.market_maker.sessions import window_end
from backend.features.ventures.rules import LeftoverClaim, QuotaGrant, VentureWords
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket

# Pregões da emissão, contando o do anúncio: primeiro a preferência dos cotistas, depois a
# sobra aberta a todos. Ao fim do último, o que não vendeu não nasce
PREFERENCE_SESSIONS = 10
LEFTOVER_SESSIONS = 5

# O tamanho máximo de uma emissão, como fração das cotas em circulação no anúncio
ISSUANCE_LIMIT = Decimal(1)


def issuance_price(nav: float | Decimal) -> Decimal:
    """O preço fixo da sobra de uma emissão: o PL por cota de hoje, arredondado ao centavo."""
    return Decimal(str(round(float(nav), 2)))


def issuance_windows(announced_on: date) -> tuple[date, date]:
    """O último pregão da preferência e o da sobra de uma emissão anunciada em `announced_on`."""
    preference_ends_on = window_end(announced_on, PREFERENCE_SESSIONS)
    leftover_starts_on = next_business_day(preference_ends_on)
    return preference_ends_on, window_end(leftover_starts_on, LEFTOVER_SESSIONS)


def assembly_running(words: VentureWords) -> str:
    """Por que a emissão espera o resultado de uma assembleia."""
    return (
        f"{words.venture.the.capitalize()} tem uma assembleia em andamento e não emite "
        f"{words.quotas} até o resultado"
    )


class Issuances[V: Venture]:
    """As emissões das entidades, do anúncio ao encerramento."""

    def __init__(self, market: VentureMarket[V]) -> None:
        self._market = market

    def announce(self, venture: V, size: Decimal) -> FundIssuanceDTO:
        """Anuncia a emissão de `size` cotas novas ao PL por cota de hoje, que fica fixo até o fim.

        Cada jogador cotista ganha o direito de comprar `size x (cotas dele / cotas em
        circulação)` cotas, arredondado para baixo, nos primeiros pregões; o que sobra abre a todos.
        O caixa recebido sobe junto com as cotas, e por isso o PL por cota de quem não comprou
        segue o mesmo.
        """
        market = self._market
        words = market.rules.words
        market.buyback.sync(venture)
        nav = market.nav(venture)
        account = venture.account
        if nav is None or not venture.listed:
            raise ConflictError(
                f"A emissão vale para {words.venture.a} com a oferta pública aberta"
            )
        if account.offer_remaining is not None or venture.issuance is not None:
            raise ConflictError(
                f"{words.venture.the.capitalize()} já tem uma oferta ou emissão em andamento"
            )
        if venture.buyback is not None:
            raise ConflictError(f"Encerre a recompra antes de emitir {words.quotas}")
        if FundAssemblyAgenda.REPLACE_MANAGER in venture.assemblies:
            raise ConflictError(assembly_running(words))
        if (block := market.rules.issuance_block(venture)) is not None:
            raise ConflictError(block)
        if size <= 0 or size != size.to_integral_value():
            raise UnprocessableEntityError(
                f"Informe uma quantidade inteira de {words.quotas}"
            )
        if size > account.quotas * ISSUANCE_LIMIT:
            raise UnprocessableEntityError(
                f"Uma emissão vai até {format_quantity(account.quotas * ISSUANCE_LIMIT)} {words.quotas}"
            )

        today = market.engine.current_date
        preference_ends_on, ends_on = issuance_windows(today)
        rights = self._rights_of(venture, size)
        issuance = repository.venture.create_issuance(
            venture.terms.id,
            FundIssuanceDTO(
                id=0,
                announced_on=today,
                quotas=size,
                price=issuance_price(nav),
                preference_ends_on=preference_ends_on,
                ends_on=ends_on,
                sold=Decimal(0),
                closed_on=None,
                book_price=venture.book_price,
            ),
            rights,
        )
        venture.issuance = issuance
        venture.issuance_rights = {right.player_id: right for right in rights}
        market.announce(
            today,
            market.rules.headlines().issuance_opened(
                venture.ticker, size, issuance.price
            ),
        )
        return issuance

    def subscribe(self, venture: V, player: PlayerDTO, quotas: Decimal) -> None:
        """O cotista compra `quotas` da preferência ao preço da emissão, dentro do direito que resta.

        A compra é direta: o caixa dele paga, a cota vira posição e o dinheiro entra no caixa da
        entidade junto com a cota nova.
        """
        market = self._market
        words = market.rules.words
        engine = market.engine
        issuance = venture.issuance
        today = engine.current_date
        if issuance is None or venture.issuance_phase(today) != "preference":
            raise ConflictError("A preferência desta emissão não está aberta")
        if quotas <= 0 or quotas != quotas.to_integral_value():
            raise UnprocessableEntityError(
                f"Informe uma quantidade inteira de {words.quotas}"
            )
        right = venture.issuance_rights.get(player.id)
        left = right.rights - right.bought if right else Decimal(0)
        if right is None or quotas > left:
            raise UnprocessableEntityError(
                f"Você tem direito a mais {format_quantity(left)} {words.quotas} nesta emissão"
            )
        cost = issuance.price * quotas
        if engine.get_cash(player.client_id) < cost:
            raise UnprocessableEntityError(
                f"Caixa insuficiente para comprar as {words.quotas}"
            )

        account = venture.account
        engine.broker.buy_from_fund(
            player.client_id, venture.ticker, quotas, issuance.price
        )
        account.subscribe(quotas)
        engine.credit_fund_offer(
            account.client_id, cost, account.cash_events.offer_proceeds
        )
        repository.venture.record_offer_sale(
            venture.terms.id,
            VentureOfferSaleDTO(
                day=today,
                buyer_player_id=player.id,
                quotas=quotas,
                price=issuance.price,
                issuance_id=issuance.id,
            ),
        )
        venture.issuance_rights[player.id] = right.model_copy(
            update={"bought": right.bought + quotas}
        )
        self.add_sold(venture, quotas)
        repository.venture.save_issuance(
            issuance, list(venture.issuance_rights.values())
        )
        # A preferência que esgota a emissão a encerra na hora
        if (
            venture.issuance is not None
            and venture.issuance.sold >= venture.issuance.quotas
        ):
            self.close(venture, today)
        market.save(venture)

    def add_sold(self, venture: V, quotas: Decimal) -> None:
        """Soma as cotas que acabaram de nascer no contador da emissão; o que persiste é a venda gravada em `venture_offer_sales`."""
        issuance = venture.issuance
        if issuance is None:
            return
        venture.issuance = issuance.model_copy(update={"sold": issuance.sold + quotas})

    def advance(self, venture: V, today: date) -> None:
        """A virada do dia da emissão: a sobra vira a oferta do emissor; passado o fim, ela encerra.

        O saldo da sobra sai de `quotas - sold`, gravados, e por isso a emissão em andamento
        sobrevive a parar e retomar a partida.
        """
        issuance = venture.issuance
        if issuance is None:
            return
        if today > issuance.ends_on:
            self.close(venture, today)
        elif venture.issuance_phase(today) == "leftover":
            leftover = issuance.quotas - issuance.sold
            venture.account.offer_remaining = leftover if leftover > 0 else None

    def leftover_purchases(self, today: date) -> dict[str, QuotaGrant]:
        """O que o formador de mercado compra em cada emissão que fecha hoje, por ticker.

        As emissões do mesmo dia vão juntas à regra do tipo, que divide entre elas o que há
        para comprar.
        """
        claims: list[LeftoverClaim[V]] = []
        for venture in self._market.ventures.values():
            issuance, left = venture.issuance, venture.account.offer_remaining
            if (
                venture.listed
                and issuance is not None
                and venture.nav is not None
                and left
                and today >= issuance.ends_on
            ):
                claims.append(LeftoverClaim(venture, left, issuance.price))
        grants = self._market.rules.leftover_grants(claims)
        return {
            claim.venture.ticker: grant
            for claim, grant in zip(claims, grants, strict=True)
        }

    def buy_leftover(self, venture: V, grant: QuotaGrant) -> None:
        """Depois dos jogadores e dos bots, as cotas que o formador de mercado compra da sobra nascem nas mãos dele ao preço fixo da emissão, pagas com o caixa sintético dele."""
        market = self._market
        issuance, account = venture.issuance, venture.account
        left, quotas = account.offer_remaining, grant.quotas
        if issuance is None or not left or quotas <= 0:
            return
        price = issuance.price
        account.offer_remaining = left - quotas if left > quotas else None
        account.subscribe_maker(quotas, price)
        market.engine.credit_fund_subscription(
            account.client_id, quotas * price, account.cash_events.maker_subscription
        )
        market.rules.grant_paid(grant)
        account.record_trade(quotas, price)
        market.record_offer_sale(venture.ticker, None, quotas, price)

    def close_if_over(self, venture: V, today: date) -> None:
        """A emissão vale até o fim do último pregão da sobra, ou até vender tudo."""
        issuance = venture.issuance
        if issuance is not None and (
            today >= issuance.ends_on or issuance.sold >= issuance.quotas
        ):
            self.close(venture, today)

    def close(self, venture: V, day: date) -> None:
        """Encerra a emissão: tira a sobra do livro e grava o fechamento; o que não vendeu não nasce."""
        market = self._market
        issuance = venture.issuance
        if issuance is None:
            return
        market.offer_orders.close(venture.ticker)
        closed = issuance.model_copy(update={"closed_on": day})
        repository.venture.save_issuance(closed, list(venture.issuance_rights.values()))
        venture.issuance = None
        venture.issuance_rights = {}
        market.save(venture)
        market.announce(
            day,
            market.rules.headlines().issuance_closed(
                venture.ticker, closed.sold, closed.quotas
            ),
        )

    def _rights_of(self, venture: V, size: Decimal) -> list[VentureIssuanceRightDTO]:
        """O retrato dos cotistas no anúncio: o direito de cada jogador pela proporção que ele tem.

        Bots e formador de mercado ficam sem preferência e compram a sobra pelo livro.
        """
        market = self._market
        total = venture.account.quotas
        rights: list[VentureIssuanceRightDTO] = []
        for player in market.participants():
            if player.kind == PlayerKind.BOT:
                continue
            position = market.engine.broker.get_positions(player.client_id).get(
                venture.ticker
            )
            if position is None or position.size <= 0:
                continue
            quotas = (size * position.size / total).to_integral_value(
                rounding=ROUND_FLOOR
            )
            if quotas > 0:
                rights.append(
                    VentureIssuanceRightDTO(
                        player_id=player.id, rights=quotas, bought=Decimal(0)
                    )
                )
        return rights
