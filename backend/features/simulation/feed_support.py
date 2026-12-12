"""O que os feeds de tela têm em comum: entregar a cada assinante do evento o dado que só o servidor monta."""

from __future__ import annotations

import logging
from collections.abc import Callable, Collection, Iterable
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import HTTPException

from backend.core.decorators.transactional_method import savepoint
from backend.core.dto.base import BaseDTO
from backend.core.dto.player import PlayerDTO
from backend.core.runtime.realtime import notify, subscribed_clients
from backend.core.runtime.user_manager import UserManager

if TYPE_CHECKING:
    from backend.features.funds.fund_book import FundBook

logger = logging.getLogger(__name__)

# Status com que uma prévia recusa por regra: o pedido não cabe no estado de agora (409) ou nos dados (422)
RULE_REFUSAL_STATUS = (409, 422)


def refusal_reason(exc: HTTPException) -> str | None:
    """O motivo da recusa quando `exc` é recusa de regra da prévia; permissão, recurso inexistente e falha do servidor não são recusa."""
    return str(exc.detail) if exc.status_code in RULE_REFUSAL_STATUS else None


def refusal_mark(reason: str) -> tuple:
    """Marca de uma prévia recusada: o mesmo motivo sai uma vez, um motivo novo sai de novo."""
    return ("refused", reason)


def publish_each(
    event: str,
    build: Callable[[PlayerDTO], Iterable[BaseDTO]],
    only: Collection[UUID] | None = None,
) -> None:
    """
    Monta e entrega o dado a cada cliente que assina `event`, só a ele; sem assinante nada é
    montado. `only` restringe a quem o dado mudou. `build` devolve um payload por conta do
    jogador (nenhum, quando não há o que mostrar).
    """
    for client_id in subscribed_clients(event):
        if only is not None and client_id not in only:
            continue
        player = UserManager.get_player(client_id)
        if player is None:
            continue
        for payload in build(player):
            notify(event, payload.to_json(), to=client_id)


def guarded(step: Callable[[], None], label: str) -> None:
    """Uma falha ao publicar uma tela não derruba o dia nem as demais telas, e o que ela gravou se desfaz."""
    try:
        with savepoint():
            step()
    except Exception:
        logger.exception("Erro ao publicar %s", label)


def operated_accounts(
    funds: FundBook | None, player: PlayerDTO, *, managed_only: bool = False
) -> list[tuple[int | None, UUID]]:
    """As contas do jogador no motor, como (id da gestora, client_id): a pessoal (id nulo) e as gestoras que ele opera, ou só gere."""
    accounts: list[tuple[int | None, UUID]] = [(None, player.client_id)]
    if funds is not None:
        owned = (
            funds.managed_by(player.id)
            if managed_only
            else funds.operated_by(player.id)
        )
        accounts += [(fund.terms.id, fund.account.client_id) for fund in owned]
    return accounts
