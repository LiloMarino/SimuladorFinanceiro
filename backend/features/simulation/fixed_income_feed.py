"""
O aviso da lista de renda fixa: a lista inteira de cada conta que o assinante opera, e a oferta
de cada debênture que ele tem aberta.

O pregão, o catálogo do mês, a compra, o resgate, os bancos e as debêntures mudam esses dados:
cada mudança só marca, e a publicação sai uma vez, ao fechar a operação mais externa, com o
estado final.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.player import PlayerDTO
from backend.core.runtime.realtime import notify, subscribed_clients
from backend.features.realtime.schemas import FixedIncomeListUpdateEventDTO
from backend.features.simulation.day_feed import FIXED_INCOME_OFFER_EVENT
from backend.features.simulation.feed_support import (
    guarded,
    operated_accounts,
    publish_each,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

FIXED_INCOME_LIST_EVENT = "fixed_income_list_update"


class FixedIncomeFeed:
    """Os avisos da renda fixa de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Algo na renda fixa mudou (catálogo, taxa, volume ou carteira)."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        if not self._changed:
            return
        self._changed = False
        guarded(self._publish_lists, "a lista de renda fixa")
        guarded(self._publish_debentures, "as ofertas das debêntures")

    def _publish_lists(self) -> None:
        simulation = self._simulation

        def build(player: PlayerDTO) -> list[FixedIncomeListUpdateEventDTO]:
            return [
                FixedIncomeListUpdateEventDTO(
                    offers=simulation.get_fixed_offers(client_id), account=account
                )
                for account, client_id in operated_accounts(simulation._funds, player)
            ]

        publish_each(FIXED_INCOME_LIST_EVENT, build)

    def _publish_debentures(self) -> None:
        for asset in self._simulation.get_debenture_assets():
            event = f"{FIXED_INCOME_OFFER_EVENT}:{asset.asset_uuid}"
            if subscribed_clients(event):
                notify(event, self._simulation.offer_of(asset).to_json())
