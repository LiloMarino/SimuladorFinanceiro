"""As ações de uma entidade como as telas as veem: quem tem o papel, quem comprou na oferta e as
contas dos diálogos de emissão, de preferência e de recompra."""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from decimal import ROUND_FLOOR, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.fund import (
    FundBuybackPreviewDTO,
    FundHolderDTO,
    FundHolderKind,
    FundIssuanceSubscriptionPreviewDTO,
    FundOfferBuyerDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    VentureIssuancePreviewDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import PlayerKind
from backend.core.utils import ratio, required
from backend.features.ventures.issuance import ISSUANCE_LIMIT
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

MAKER_NICKNAME = "Formador de mercado"
BOTS_NICKNAME = "Bots"


def holders(
    engine: SimulationEngine,
    venture: Venture,
    players: Sequence[PlayerDTO],
    colors: Mapping[int, str],
) -> list[FundHolderDTO]:
    """Jogadores, bots e o formador de mercado com o papel, do maior para o menor."""
    total = venture.account.quotas
    found: list[FundHolderDTO] = []
    for player in players:
        position = engine.broker.get_positions(player.client_id).get(venture.ticker)
        if position is None or position.size <= 0:
            continue
        found.append(
            FundHolderDTO(
                kind="bot" if player.kind == PlayerKind.BOT else "player",
                player_id=player.id,
                nickname=player.nickname,
                color=colors.get(player.id),
                quotas=position.size,
                share=ratio(position.size, total),
            )
        )
    maker = venture.account.maker_quotas
    if maker > 0:
        found.append(
            FundHolderDTO(
                kind="maker",
                player_id=None,
                nickname=MAKER_NICKNAME,
                color=None,
                quotas=maker,
                share=ratio(maker, total),
            )
        )
    return sorted(found, key=lambda holder: holder.quotas, reverse=True)


def offer_buyers(
    sales: Sequence[VentureOfferSaleDTO],
    players: Sequence[PlayerDTO],
    colors: Mapping[int, str],
) -> list[FundOfferBuyerDTO]:
    """Os compradores da oferta: cada jogador com o que levou, os bots somados e o formador de
    mercado, quando ele levou papéis."""
    bots_by_player = {player.id: player.kind == PlayerKind.BOT for player in players}
    by_player: dict[int, Decimal] = defaultdict(Decimal)
    bots = maker = Decimal(0)
    for sale in sales:
        if sale.buyer_player_id is None:
            maker += sale.quotas
        elif bots_by_player.get(sale.buyer_player_id, False):
            bots += sale.quotas
        else:
            by_player[sale.buyer_player_id] += sale.quotas
    nicknames = {player.id: player.nickname for player in players}
    buyers = [
        FundOfferBuyerDTO(
            kind="player",
            player_id=player_id,
            nickname=nicknames[player_id],
            color=colors.get(player_id),
            quotas=quotas,
        )
        for player_id, quotas in sorted(
            by_player.items(), key=lambda item: item[1], reverse=True
        )
        if player_id in nicknames
    ]
    others: list[tuple[FundHolderKind, str, Decimal]] = [
        ("bot", BOTS_NICKNAME, bots),
        ("maker", MAKER_NICKNAME, maker),
    ]
    for kind, nickname, quotas in others:
        if quotas > 0:
            buyers.append(
                FundOfferBuyerDTO(
                    kind=kind,
                    player_id=None,
                    nickname=nickname,
                    color=None,
                    quotas=quotas,
                )
            )
    return buyers


def quotas_of(engine: SimulationEngine, venture: Venture, player: PlayerDTO) -> Decimal:
    """O que `player` tem do papel na carteira pessoal."""
    position = engine.broker.get_positions(player.client_id).get(venture.ticker)
    return position.size if position else Decimal(0)


def share_of(quotas: Decimal, total: Decimal) -> Decimal:
    return quotas / total if total > 0 else Decimal(0)


def keeps_control(quotas: Decimal, total: Decimal) -> bool:
    """Mais da metade dos papéis em circulação governa a entidade."""
    return quotas >= control_quotas(total)


def control_quotas(total: Decimal) -> Decimal:
    """Os papéis que dão o controle: mais da metade dos em circulação."""
    return Decimal(math.floor(total / 2) + 1)


def issuance_preview(
    engine: SimulationEngine,
    venture: Venture,
    manager: PlayerDTO,
    nav: Decimal,
    quotas: Decimal,
) -> VentureIssuancePreviewDTO:
    """Uma emissão de `quotas` ao PL por cota de hoje: o caixa que entra e o controle de quem
    comanda."""
    total = venture.account.quotas
    mine = quotas_of(engine, venture, manager)
    total_after = total + quotas
    rights = (quotas * mine / total).to_integral_value(rounding=ROUND_FLOOR)
    raised = nav * quotas
    return VentureIssuancePreviewDTO(
        quotas=quotas,
        price=nav,
        raised=raised,
        commission=engine.offer_commission_on(raised),
        total_after=total_after,
        limit=total * ISSUANCE_LIMIT,
        share_now=share_of(mine, total),
        share_if_skip=share_of(mine, total_after),
        keeps_control_if_skip=keeps_control(mine, total_after),
        share_if_buy=share_of(mine + rights, total_after),
        keeps_control_if_buy=keeps_control(mine + rights, total_after),
        manager_rights=rights,
        manager_cost=nav * rights,
    )


def subscription_preview(
    engine: SimulationEngine,
    venture: Venture,
    viewer: PlayerDTO,
    quotas: Decimal,
) -> FundIssuanceSubscriptionPreviewDTO:
    """Comprar `quotas` da preferência: o custo, o caixa e a parte do jogador depois da compra.
    A venda é de uma entidade com emissão aberta."""
    issuance = required(venture.issuance)
    right = venture.issuance_rights.get(viewer.id)
    left = right.rights - right.bought if right else Decimal(0)
    cost = issuance.price * quotas
    cash = engine.get_cash(viewer.client_id)
    # A compra da preferência não paga comissão: o caixa paga só o preço das cotas inteiras
    affordable = (
        (cash / issuance.price).to_integral_value(rounding=ROUND_FLOOR)
        if issuance.price > 0
        else Decimal(0)
    )
    mine = quotas_of(engine, venture, viewer)
    return FundIssuanceSubscriptionPreviewDTO(
        quotas=quotas,
        price=issuance.price,
        cost=cost,
        cash_enough=cash >= cost,
        max_quotas=max(Decimal(0), min(left, affordable)),
        my_quotas_after=mine + quotas,
        my_share_after=share_of(mine + quotas, venture.account.quotas + quotas),
        rights_left_after=max(Decimal(0), left - quotas),
    )


def buyback_preview(
    engine: SimulationEngine,
    venture: Venture,
    manager: PlayerDTO,
    nav: Decimal,
    quantity: Decimal,
    max_price: Decimal,
) -> FundBuybackPreviewDTO:
    """Uma recompra de `quantity` a até `max_price`: o custo do ágio, o caixa e o PL por cota
    que fica."""
    total = venture.account.quotas
    cost = max_price * quantity
    cash = engine.get_cash(venture.account.client_id)
    total_after = total - quantity
    mine = quotas_of(engine, venture, manager)
    return FundBuybackPreviewDTO(
        quantity=quantity,
        max_price=max_price,
        nav=nav,
        premium=max_price / nav - 1,
        cost=cost,
        premium_cost=max(Decimal(0), quantity * (max_price - nav)),
        cash_after=cash - cost,
        cash_enough=cash >= cost,
        nav_after=(nav * total - cost) / total_after if total_after > 0 else Decimal(0),
        total_after=total_after,
        share_now=share_of(mine, total),
        share_after=share_of(mine, total_after),
        keeps_control_after=keeps_control(mine, total_after),
    )
