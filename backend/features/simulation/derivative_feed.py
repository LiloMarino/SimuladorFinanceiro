"""
Os avisos das telas de opções e de contratos futuros: o servidor entrega pronto o que a tela
mostra, a quem a tem aberta.

- A tabela de séries e as prévias derivam do pedido do cliente (assinatura com parâmetro): a
  rota HTTP registra o último pedido dele e cada pregão recalcula para quem ainda assina.
- Os contratos futuros e as posições vão por conta: a pessoal e a de cada gestora que o
  jogador opera.
- Sem a regra na partida, ou sem assinante, nada é montado.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import HTTPException

from backend.core.dto.base import BaseDTO
from backend.core.dto.derivative import (
    FutureContractOrderDTO,
    FutureContractPreviewDTO,
    OptionOrderDTO,
    OptionPreviewDTO,
    OptionSeriesPageDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.features.derivatives import views
from backend.features.realtime.client_requests import ClientRequests
from backend.features.realtime.schemas import (
    DerivativePositionsEventDTO,
    FutureContractPreviewEventDTO,
    FutureContractsUpdateEventDTO,
    OptionPreviewEventDTO,
    OptionSeriesEventDTO,
)
from backend.features.simulation.feed_support import (
    guarded,
    operated_accounts,
    publish_each,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

SERIES_EVENT = "option_series"
OPTION_PREVIEW_EVENT = "option_preview"
FUTURE_PREVIEW_EVENT = "future_contract_preview"
FUTURES_EVENT = "future_contracts_update"
POSITIONS_EVENT = "derivative_positions_update"


# O ativo da tabela e o preço combinado que está na tela
type SeriesRequest = tuple[str, Decimal | None]


@dataclass
class Watched[R]:
    """O último pedido do cliente e a conta em que a tela dele está."""

    requester: UUID
    account: int | None
    request: R


class WatchedRequests[R]:
    """Os pedidos registrados de um aviso com parâmetro (ativo ou contrato)."""

    def __init__(
        self, prefix: str, build: Callable[[UUID, Watched[R]], BaseDTO], label: str
    ):
        self._requests = ClientRequests[Watched[R]](prefix)
        # Parâmetros com pedido registrado: a publicação só olha para eles
        self._watched: set[str] = set()
        self._build = build
        self._label = label

    def remember(self, key: str, watched: Watched[R]) -> None:
        self._requests.remember(key, watched.requester, watched)
        self._watched.add(key)

    def publish(
        self, acting: Callable[[UUID, int | None], UUID], only: str | None = None
    ) -> None:
        for key in list(self._watched) if only is None else [only]:
            pending = self._requests.pending(key)
            if not pending:
                self._watched.discard(key)
            for client_id, watched in pending.items():
                guarded(
                    partial(self._send, acting, key, client_id, watched), self._label
                )

    def _send(
        self,
        acting: Callable[[UUID, int | None], UUID],
        key: str,
        client_id: UUID,
        watched: Watched[R],
    ) -> None:
        try:
            account = acting(watched.requester, watched.account)
        except HTTPException:
            # Quem deixou de operar a conta deixa de receber o dado dela
            return
        self._requests.send(key, client_id, self._build(account, watched))


class DerivativeFeed:
    """Os avisos de opções e futuros de uma partida; os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._series = WatchedRequests[SeriesRequest](
            SERIES_EVENT, self._series_event, "as séries de opções"
        )
        self._option_previews = WatchedRequests[OptionOrderDTO](
            OPTION_PREVIEW_EVENT, self._option_event, "a prévia da opção"
        )
        self._future_previews = WatchedRequests[FutureContractOrderDTO](
            FUTURE_PREVIEW_EVENT, self._future_event, "a prévia do contrato futuro"
        )

    @property
    def _desk(self):
        return self._simulation._engine.derivatives

    # Assinaturas

    def watch_series(
        self,
        requester: UUID,
        account: int | None,
        ticker: str,
        strike: Decimal | None,
    ) -> OptionSeriesPageDTO:
        acting = self._simulation.acting_client(requester, account)
        page = views.series_page(self._desk, acting, ticker, strike)
        self._series.remember(ticker, Watched(requester, account, (ticker, strike)))
        return page

    def watch_option_preview(
        self, requester: UUID, account: int | None, order: OptionOrderDTO
    ) -> OptionPreviewDTO:
        acting = self._simulation.acting_client(requester, account)
        preview = views.option_preview(self._desk, acting, order)
        self._option_previews.remember(order.ticker, Watched(requester, account, order))
        return preview

    def watch_future_preview(
        self, requester: UUID, account: int | None, order: FutureContractOrderDTO
    ) -> FutureContractPreviewDTO:
        acting = self._simulation.acting_client(requester, account)
        preview = views.future_preview(self._desk, acting, order)
        self._future_previews.remember(
            order.contract.value, Watched(requester, account, order)
        )
        return preview

    def _series_event(
        self, client_id: UUID, watched: Watched[SeriesRequest]
    ) -> OptionSeriesEventDTO:
        ticker, strike = watched.request
        return OptionSeriesEventDTO(
            page=views.series_page(self._desk, client_id, ticker, strike),
            account=watched.account,
            strike=strike,
        )

    def _option_event(
        self, client_id: UUID, watched: Watched[OptionOrderDTO]
    ) -> OptionPreviewEventDTO:
        return OptionPreviewEventDTO(
            preview=views.option_preview(self._desk, client_id, watched.request),
            account=watched.account,
        )

    def _future_event(
        self, client_id: UUID, watched: Watched[FutureContractOrderDTO]
    ) -> FutureContractPreviewEventDTO:
        return FutureContractPreviewEventDTO(
            preview=views.future_preview(self._desk, client_id, watched.request),
            account=watched.account,
        )

    # Publicação

    def publish_day(self) -> None:
        """A cada pregão, o dado novo vai a quem tem as telas abertas."""
        if not self._desk.enabled:
            return
        acting = self._simulation.acting_client
        self._series.publish(acting)
        self._option_previews.publish(acting)
        self._future_previews.publish(acting)
        guarded(self._publish_futures, "os contratos futuros")
        guarded(self._publish_positions, "as posições em opções e futuros")

    def traded(self, client_id: UUID, ticker: str | None) -> None:
        """Um negócio mudou a conta: quem a opera com a tela aberta recebe o dado novo."""
        audience = set(self._simulation._engine.audience(client_id)[0])
        guarded(lambda: self._publish_positions(audience), "as posições")
        guarded(lambda: self._publish_futures(audience), "os contratos futuros")
        if ticker is not None:
            self._series.publish(self._simulation.acting_client, only=ticker)

    def _publish_futures(self, only: set[UUID] | None = None) -> None:
        def build(player: PlayerDTO) -> list[FutureContractsUpdateEventDTO]:
            return [
                FutureContractsUpdateEventDTO(
                    page=views.futures_page(self._desk, client_id), account=account
                )
                for account, client_id in operated_accounts(
                    self._simulation._funds, player
                )
            ]

        publish_each(FUTURES_EVENT, build, only)

    def _publish_positions(self, only: set[UUID] | None = None) -> None:
        def build(player: PlayerDTO) -> list[DerivativePositionsEventDTO]:
            return [
                DerivativePositionsEventDTO(
                    positions=views.positions(self._desk, client_id), account=account
                )
                for account, client_id in operated_accounts(
                    self._simulation._funds, player
                )
            ]

        publish_each(POSITIONS_EVENT, build, only)
