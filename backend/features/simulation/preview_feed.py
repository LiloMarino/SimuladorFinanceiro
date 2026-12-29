"""
Os avisos das prévias: o servidor entrega a resposta recalculada, ou o motivo da recusa, a quem
ainda tem o pedido aberto na tela.

Cada prévia deriva do pedido do cliente (assinatura com parâmetro): a rota HTTP responde na
hora e registra o último pedido dele no evento `{prefix}:{assunto}`; ao fechar a operação em
curso, o servidor recalcula para quem ainda assina e entrega só àquele cliente, sem reenviar a
prévia igual. Recalcula quando muda o que a prévia lê (`Reads`).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from enum import Flag, auto
from typing import TYPE_CHECKING, Any
from uuid import UUID

from fastapi import HTTPException

from backend.core.dto.base import BaseDTO
from backend.core.dto.player import PlayerDTO
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.runtime.user_manager import UserManager
from backend.features.realtime.client_requests import ClientRequests
from backend.features.simulation.feed_support import (
    guarded,
    refusal_mark,
    refusal_reason,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

# A conta que mexeu: quem a recebe no tempo real e a gestora dona (nula na conta pessoal)
type MovedAccount = tuple[UUID, int | None]


class Reads(Flag):
    """O que uma prévia lê: a mudança de qualquer um deles a recalcula."""

    # Gestoras, bancos e empresas: papel, oferta, taxas, donos, carteira e congelamento
    VENTURES = auto()
    # A data e os preços do pregão
    DAY = auto()
    # O caixa pessoal de quem pediu
    PERSONAL_CASH = auto()
    # O caixa da gestora que é o assunto do pedido
    FUND_CASH = auto()
    # O caixa e o crédito da conta que opera (a do pedido)
    ACCOUNT_CASH = auto()
    CREDIT = auto()


def gone_is_refusal[T](read: Callable[[], T]) -> T:
    """Pedir de novo a prévia do que saiu da carteira é recusa de regra: o diálogo aberto mostra o motivo."""
    try:
        return read()
    except NotFoundError as exc:
        raise ConflictError(exc.detail) from exc


@dataclass(frozen=True)
class PreviewRequest:
    """O pedido do cliente: o assunto do evento, os parâmetros e a conta que opera."""

    subject: str
    params: tuple
    # Id da gestora da conta; nulo na conta pessoal
    account: int | None = None


@dataclass(frozen=True)
class PreviewKind[T: BaseDTO]:
    """Uma prévia: o evento, a conta que ela faz, o que ela lê e o aviso que a entrega."""

    # Prefixo do evento `{prefix}:{assunto}`
    prefix: str
    # O pedido vira o resultado da prévia, com a permissão que o jogador tem agora
    compute: Callable[[Simulation, PlayerDTO, PreviewRequest], T]
    # Monta o aviso com o pedido e a prévia ou o motivo da recusa
    event: Callable[[PreviewRequest, T | None, str | None], BaseDTO]
    reads: Reads
    # A partida precisa da expansão que a prévia lê
    ensure: Callable[[Simulation], object] = lambda sim: None


@dataclass
class WatchedPreview:
    """O último pedido do cliente no evento e o que o último envio mostrou (a prévia ou a recusa)."""

    request: PreviewRequest
    seen: Any = None


class PreviewFeed:
    """As prévias de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._requests: dict[str, ClientRequests[WatchedPreview]] = {}
        # Assuntos com pedido registrado por tipo: a publicação só olha para eles
        self._watched: set[tuple[PreviewKind[Any], str]] = set()
        self._marked = Reads(0)
        self._moved: set[MovedAccount] = set()
        self._credit: set[MovedAccount] = set()

    # Marcas do que a prévia lê

    def ventures_changed(self) -> None:
        """Algo nas gestoras, nos bancos ou nas empresas mudou."""
        self._marked |= Reads.VENTURES

    def day_passed(self) -> None:
        """O pregão mudou a data e os preços de todas as prévias."""
        self._marked |= Reads.DAY

    def cash_moved(self, audience: Iterable[UUID], account: int | None) -> None:
        """O caixa da conta `account` mexeu."""
        self._moved.update((recipient, account) for recipient in audience)

    def credit_changed(self, audience: Iterable[UUID], account: int | None) -> None:
        """O crédito da conta `account` mudou."""
        self._credit.update((recipient, account) for recipient in audience)

    # Pedido do cliente

    def watch[T: BaseDTO](
        self,
        kind: PreviewKind[T],
        player: PlayerDTO,
        subject: str,
        params: tuple,
        account: int | None = None,
    ) -> T:
        """Calcula a prévia, responde e deixa o pedido registrado para os próximos avisos."""
        # Partida sem expansão recusa antes de registrar qualquer pedido
        kind.ensure(self._simulation)
        watched = WatchedPreview(PreviewRequest(subject, params, account))
        try:
            preview = kind.compute(self._simulation, player, watched.request)
        except HTTPException as exc:
            # Só a recusa de regra registra o pedido: o aviso traz o motivo e a prévia que voltar a caber
            reason = refusal_reason(exc)
            if reason is not None:
                watched.seen = refusal_mark(reason)
                self._register(kind, player, watched)
            raise
        watched.seen = preview
        self._register(kind, player, watched)
        return preview

    def _register(
        self, kind: PreviewKind[Any], player: PlayerDTO, watched: WatchedPreview
    ) -> None:
        requests = self._requests.setdefault(
            kind.prefix, ClientRequests[WatchedPreview](kind.prefix)
        )
        subject = watched.request.subject
        requests.remember(subject, player.client_id, watched)
        self._watched.add((kind, subject))

    # Publicação ao fechar a operação

    def flush(self) -> None:
        """Entrega a prévia nova a quem a tem aberta; sem mudança marcada não sai nada."""
        if not (self._marked or self._moved or self._credit):
            return
        marked, moved, credit = self._marked, self._moved, self._credit
        self._marked, self._moved, self._credit = Reads(0), set(), set()
        for kind, subject in list(self._watched):
            pending = self._requests[kind.prefix].pending(subject)
            if not pending:
                self._watched.discard((kind, subject))
                continue
            for client_id, watched in pending.items():
                if kind.reads & marked or _account_moved(
                    kind, client_id, watched.request, moved, credit
                ):
                    guarded(
                        lambda kind=kind, client_id=client_id, watched=watched: (
                            self._send(kind, client_id, watched)
                        ),
                        "a prévia",
                    )

    def _send(
        self, kind: PreviewKind[Any], client_id: UUID, watched: WatchedPreview
    ) -> None:
        player = UserManager.get_player(client_id)
        if player is None:
            return
        preview: BaseDTO | None = None
        refused: str | None = None
        try:
            preview = kind.compute(self._simulation, player, watched.request)
            seen: Any = preview
        except NotFoundError as exc:
            # O pedido já foi aceito: o que sumiu depois dele (a empresa que quebrou, o título
            # vendido) é recusa, e o motivo vai à tela
            refused = str(exc.detail)
            seen = refusal_mark(refused)
        except HTTPException as exc:
            refused = refusal_reason(exc)
            if refused is None:
                raise
            seen = refusal_mark(refused)
        if seen == watched.seen:
            return
        watched.seen = seen
        self._requests[kind.prefix].send(
            watched.request.subject,
            client_id,
            kind.event(watched.request, preview, refused),
        )


def _account_moved(
    kind: PreviewKind[Any],
    client_id: UUID,
    request: PreviewRequest,
    moved: set[MovedAccount],
    credit: set[MovedAccount],
) -> bool:
    """O caixa ou o crédito que mexeu é um dos que a prévia lê."""
    if Reads.PERSONAL_CASH in kind.reads and (client_id, None) in moved:
        return True
    if Reads.ACCOUNT_CASH in kind.reads and (client_id, request.account) in moved:
        return True
    if Reads.CREDIT in kind.reads and (client_id, request.account) in credit:
        return True
    # O número da conta que mexeu é sempre o de uma gestora: a conta de banco e a de empresa
    # não têm quem as receba
    return Reads.FUND_CASH in kind.reads and any(
        account == int(request.subject) for _, account in moved
    )
