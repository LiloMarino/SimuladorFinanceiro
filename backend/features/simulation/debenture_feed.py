"""
O aviso das debêntures: o mercado inteiro, com as ofertas e os títulos de cada conta que o
assinante opera.

O pregão, a compra e a venda mudam esses dados: cada mudança só marca, e a publicação sai
uma vez, ao fechar a operação mais externa, com o estado final.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.player import PlayerDTO
from backend.features.realtime.schemas import DebentureUpdateEventDTO
from backend.features.simulation.feed_support import (
    guarded,
    operated_accounts,
    publish_each,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


class DebentureFeed:
    """O aviso das debêntures de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Algo nas debêntures mudou (oferta, preço do dia ou carteira)."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        if not self._changed:
            return
        self._changed = False
        # O volume à venda e a carteira também aparecem na lista de renda fixa
        self._simulation._fixed_income_feed.mark()
        guarded(self._publish, "o mercado de debêntures")

    def _publish(self) -> None:
        simulation = self._simulation

        def build(player: PlayerDTO) -> list[DebentureUpdateEventDTO]:
            return [
                DebentureUpdateEventDTO(
                    market=simulation.get_debentures(client_id), account=account
                )
                for account, client_id in operated_accounts(simulation._funds, player)
            ]

        publish_each("debentures_update", build)
